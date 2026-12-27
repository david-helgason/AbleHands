// hands: a small tool for touching one Mac app through Accessibility, one named control at a
// time. It looks (see, menus, where), it acts on one control (press, set, pick, ensure, menu),
// and it runs recipes: files of such steps that end in a check.
//
// The app is Logic Pro unless told otherwise: --app BUNDLE_ID on any command, HANDS_APP in the
// environment, or "app" in a recipe. Logic is where the tool grew up, so some steps (select a
// Mixer strip, --each-track, the two known audio alerts) only make sense there, and where the
// text below says "project" read "the app's document window".
//
// Looking:
//   hands where
//   hands find-for PATH                  a find that names exactly the control at PATH (from `see`): for writing recipes
//   hands steps RECIPE.json              the recipe's steps in full, shared blocks put in, and where it is proven (needs no app)
//   hands doctor                         checks this Mac: permission, apps and their versions, language (looks only)
//   hands see   [--under PATH] [--depth N] [--name TEXT] [--kind ROLE] [--pressable] [--ids] [--max N]
//   hands menus [--under "View"] [--name TEXT]
// Acting (each needs --project TEXT, which must be part of the project window's title):
//   hands press  FIND                     press the control
//   hands ensure FIND --is VALUE          press it only if its value is not VALUE, then wait for VALUE
//   hands set    FIND --to VALUE [--confirm]   (a number box that only steps up and down is stepped to VALUE)
//   hands pick   FIND                     select the table row the control sits in
//   hands menu   "View > Show Browser"    press a menu row
//   hands read|wait|look FIND             no change: print the value / wait for it / print its part
//   hands run RECIPE.json [--arg key=value]... [--first-run] [--allow-final] [--record] [--report FILE] [--each-track]
//       --record: after a run that got through, write this app version into the recipe as verified
//       --report FILE: also write what each step found to FILE (evidence for a pull request)
//       your own copy of a shipped recipe, in ~/Library/Application Support/AbleHands/recipes/APP/, is used in its place
//     (--each-track runs it once per track in the Tracks header, with track = that track's name)
// Add --dry to any of them to find every control and say what would be done, doing nothing.
// Add --in-dialog to act on a control inside an open sheet or dialog (otherwise acting is refused
// while one shows); with it, nothing outside a sheet or dialog can be found.
// With --project a find looks only in windows whose title contains that text; add --any-window
// to look in all of Logic's windows (the Sound Library, a plug-in window).
// --no-project (a step's "no_project") is for opening or creating a project: allowed only while
// Logic has no window open at all.
// One alert is known by its exact words and answered by the tool itself (logged, and said on
// stderr): Logic's "The last selected audio interface is not available." gets its OK.
// FIND is: [--in Kind:Name]... [--kind KIND] [--name NAME | --name-has TEXT] [--id IDENTIFIER] [--value VALUE]
// It must match exactly one control; none or several is a failure, never a guess.
//
//   hands choose FIND --to ROW            open a pop-up and press the row with that title
//   hands choose-path FIND --to "A > B"  open a button's menu and press a row inside its submenus
//   hands rows   FIND                     open a pop-up, print its rows, close it (value unchanged)
//   hands fill --to TEXT [--was TEXT]     write into the text field Logic has the cursor in, and confirm
//   hands click  FIND [--is VALUE]        one guarded real click, for controls that ignore a press (needs Logic in front)
//   hands unfold|fold FIND                open or close an outline row that has rows under it (a browser folder)
//   hands open FIND                       what a double click does, for controls that say "open" in hands see (a folder in a file panel)
//   hands showmenu FIND                   ask a control for its own (right-click) menu; then press a row of it
//   hands show | hide                      show the app without bringing it forward, or hide it (no --project)
//   hands download-pack FIND              Ableton Live only: select a pack row that offers a download and send Enter to Live
//                                          (other keystrokes only from a recipe's "type" and "key" steps)
//   hands close  FIND                     close a window by its close button
//   hands raise  FIND                     make a window Logic's main one (Logic stays where it is)
//   hands select FIND                     select a strip in the Mixer (the way to select a track)
// A press on a control in a Mixer strip scrolled out of sight: the strip is selected for a moment
// (Logic scrolls the Mixer to it), pressed, and the tracks selected before are selected again.
//
// Every act is aimed at one control through Accessibility, and Logic need not be in front.
// Logic 13's inspector pop-ups keep their open menu out of the tree: its rows are found by
// asking Logic what is at the pop-up's place. Only if that fails does the tool use the real
// mouse (aimedClick, heldMenu: Logic must be in front, on top at the point, and report that
// very control there) and read the held-open menu from the screen. Keys are sent only by the "type" and "key" steps of a recipe, and by download-pack. Acting is
// refused while the look-only marker exists, while Logic shows a dialog or sheet, and when the
// project window's title does not contain --project. Every act is written to
// ~/Library/Logs/AbleHands/hands.log.
//
// PATH (w0/3/1) is for looking around only: child numbers move when panels open and close.
//
// Build:  ./build   (swiftc -O -swift-version 5 Sources/hands.swift -o bin/hands)

import Carbon.HIToolbox   // IsSecureEventInputEnabled
import AppKit
import ApplicationServices
import ScreenCaptureKit
import Vision
import CryptoKit            // the mark of a block's steps

/// The app being touched, by bundle identifier: Logic Pro unless --app, HANDS_APP or a recipe's
/// "app" names another. `appName` is what messages call it (the running app's own name once found).
let logicBundleID = "com.apple.logic10"
var targetBundleID = ProcessInfo.processInfo.environment["HANDS_APP"] ?? logicBundleID
var appName = targetBundleID == logicBundleID ? "Logic Pro" : targetBundleID
func target(_ bundleID: String) { targetBundleID = bundleID; appName = bundleID == logicBundleID ? "Logic Pro" : bundleID }

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

func attribute(_ element: AXUIElement, _ name: String) -> AnyObject? {
    var value: AnyObject?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}

/// Several attributes in one question to Logic (a search asks about every control, and each
/// question is a round trip: one instead of six makes a find several times faster).
func several(_ element: AXUIElement, _ names: [String]) -> [AnyObject?] {
    var raw: CFArray?
    guard AXUIElementCopyMultipleAttributeValues(element, names as CFArray, AXCopyMultipleAttributeOptions(rawValue: 0), &raw) == .success,
          let list = raw as? [AnyObject], list.count == names.count else { return names.map { attribute(element, $0) } }
    return list.map { value in
        if value is NSNull { return nil }
        // swiftlint:disable:next force_cast
        if CFGetTypeID(value) == AXValueGetTypeID(), AXValueGetType(value as! AXValue) == .axError { return nil }
        return value
    }
}

func children(_ element: AXUIElement) -> [AXUIElement] {
    (attribute(element, kAXChildrenAttribute) as? [AXUIElement]) ?? []
}

/// The controls inside one, with their numbers. Of a list with more than 500 rows only the rows on screen: an app makes a row's
/// controls when they are asked for, and Logic with its open Library (2,000 rows) answered nothing else for minutes.
var longLists: Set<String> = []
func shown(_ kids: [AXUIElement], of element: AXUIElement) -> [(offset: Int, element: AXUIElement)] {
    let all = Array(kids.enumerated()).map { (offset: $0.offset, element: $0.element) }
    guard kids.count > 500, let rows = attribute(element, kAXRowsAttribute) as? [AXUIElement], rows.count > 500,
          let visible = attribute(element, kAXVisibleRowsAttribute) as? [AXUIElement], visible.count < rows.count else { return all }
    let hidden = Set(rows).subtracting(visible)
    longLists.insert("only the \(visible.count) rows on screen were read of a list of \(rows.count): search or scroll it first")
    return all.filter { !hidden.contains($0.element) }
}

func actions(_ element: AXUIElement) -> [String] {
    var names: CFArray?
    guard AXUIElementCopyActionNames(element, &names) == .success, let list = names as? [String] else { return [] }
    return list
}

func text(_ value: AnyObject?) -> String? {
    if let string = value as? String { return string.isEmpty ? nil : string }
    if let number = value as? NSNumber { return number.stringValue }
    return nil
}

func frame(_ element: AXUIElement) -> CGRect? {
    guard let rawPosition = attribute(element, kAXPositionAttribute),
          let rawSize = attribute(element, kAXSizeAttribute),
          CFGetTypeID(rawPosition) == AXValueGetTypeID(), CFGetTypeID(rawSize) == AXValueGetTypeID() else { return nil }
    var point = CGPoint.zero
    var size = CGSize.zero
    // swiftlint:disable force_cast
    guard AXValueGetValue(rawPosition as! AXValue, .cgPoint, &point),
          AXValueGetValue(rawSize as! AXValue, .cgSize, &size) else { return nil }
    // swiftlint:enable force_cast
    return CGRect(origin: point, size: size)
}

/// The short words for what a control can do, in place of AX's own names.
func abilities(_ element: AXUIElement) -> [String] {
    let known: [String: String] = [
        kAXPressAction as String: "press", kAXShowMenuAction as String: "menu",
        kAXIncrementAction as String: "up", kAXDecrementAction as String: "down",
        kAXConfirmAction as String: "confirm", kAXPickAction as String: "pick",
        kAXCancelAction as String: "cancel", "AXOpen": "open",
    ]
    var out = actions(element).compactMap { known[$0] }
    var settable: DarwinBoolean = false
    if AXUIElementIsAttributeSettable(element, kAXValueAttribute as CFString, &settable) == .success, settable.boolValue {
        out.append("set")
    }
    return out
}

struct Options {
    var under: String?
    var depth = 40
    var name: String?
    var kind: String?
    var pressable = false
    var ids = false
    var max = 400
}

func parse(_ arguments: [String]) -> Options {
    var options = Options()
    var index = 0
    func next() -> String {
        index += 1
        guard index < arguments.count else { fail("\(arguments[index - 1]) needs a value") }
        return arguments[index]
    }
    while index < arguments.count {
        switch arguments[index] {
        case "--under": options.under = next()
        case "--depth": options.depth = Int(next()) ?? 40
        case "--name": options.name = next().lowercased()
        case "--kind": options.kind = next().lowercased()
        case "--pressable": options.pressable = true
        case "--ids": options.ids = true
        case "--max": options.max = Int(next()) ?? 400
        default: fail("unknown option \(arguments[index])")
        }
        index += 1
    }
    return options
}

// macOS counts a command-line program under the permission of the app that started it (Terminal,
// an editor, another app). When that app has no Accessibility permission, hands starts itself again
// as a program that answers for itself, so that a permission given to bin/hands itself counts,
// whoever calls it. HANDS_OWN_PERMISSION=1 does this at once (to test the grant).
@_silgen_name("responsibility_spawnattrs_setdisclaim")
func responsibility_spawnattrs_setdisclaim(_ attrs: UnsafeMutablePointer<posix_spawnattr_t?>, _ disclaim: Int32) -> Int32
func startAgainOnOwnPermission() {
    guard ProcessInfo.processInfo.environment["HANDS_ANSWERS_FOR_ITSELF"] == nil, let path = Bundle.main.executablePath else { return }
    setenv("HANDS_ANSWERS_FOR_ITSELF", "1", 1)
    var attrs: posix_spawnattr_t?
    posix_spawnattr_init(&attrs)
    posix_spawnattr_setflags(&attrs, Int16(POSIX_SPAWN_SETEXEC))      // replaces this process: same id, same output, same time limit
    guard responsibility_spawnattrs_setdisclaim(&attrs, 1) == 0 else { return }
    var argv: [UnsafeMutablePointer<CChar>?] = CommandLine.arguments.map { strdup($0) } + [nil]
    posix_spawn(nil, path, nil, &attrs, &argv, environ)                // returns only on failure
}

func logic() -> (app: NSRunningApplication, root: AXUIElement) {
    if !AXIsProcessTrusted() {
        startAgainOnOwnPermission()   // returns only when that was tried already or could not be done
        fail("this program may not use Accessibility (the app that runs it, or bin/hands itself, needs that permission)")
    }
    // Asked three times: the system's list of running apps once came back without Logic while it was busy.
    for attempt in 0..<3 {
        if attempt > 0 { usleep(400_000) }
        for id in [targetBundleID] {
            if let app = NSRunningApplication.runningApplications(withBundleIdentifier: id).first {
                if let name = app.localizedName { appName = name }
                let root = AXUIElementCreateApplication(app.processIdentifier)
                AXUIElementSetMessagingTimeout(root, 3)
                return (app, root)
            }
        }
    }
    fail("\(appName) is not running")
}

func describe(_ element: AXUIElement) -> (kind: String, name: String?, value: String?) {
    let role = (attribute(element, kAXRoleAttribute) as? String) ?? "?"
    let kind = role.hasPrefix("AX") ? String(role.dropFirst(2)) : role
    let name = text(attribute(element, kAXTitleAttribute)) ?? text(attribute(element, kAXDescriptionAttribute))
    return (kind, name, text(attribute(element, kAXValueAttribute)))
}

var printed = 0
var visited = 0

func line(_ path: String, _ element: AXUIElement, _ options: Options) {
    let (kind, name, value) = describe(element)
    let able = abilities(element)
    if let wanted = options.kind, !kind.lowercased().contains(wanted) { return }
    if let wanted = options.name {
        let haystack = ((name ?? "") + " " + (value ?? "")).lowercased()
        if !haystack.contains(wanted) { return }
    }
    if options.pressable && !able.contains("press") { return }
    // A line with nothing to say and nothing to do is left out unless it was asked for.
    if options.kind == nil && options.name == nil && name == nil && value == nil && able.isEmpty { return }
    guard printed < options.max else { return }
    printed += 1
    var out = "\(path)  \(kind)"
    if let name { out += " \"\(name)\"" }
    if let value, value != name { out += " =\(value.prefix(60))" }
    if options.ids, let id = attribute(element, kAXIdentifierAttribute) as? String, !id.isEmpty { out += " #\(id)" }
    if !able.isEmpty { out += " [\(able.joined(separator: ","))]" }
    if let box = frame(element) { out += " (\(Int(box.minX)),\(Int(box.minY)) \(Int(box.width))×\(Int(box.height)))" }
    print(out)
}

func walk(_ element: AXUIElement, _ path: String, _ depth: Int, _ options: Options) {
    visited += 1
    guard visited < 30_000 else { return }
    line(path, element, options)
    guard depth < options.depth else { return }
    for (index, child) in shown(children(element), of: element) {
        walk(child, "\(path)/\(index)", depth + 1, options)
    }
}

func element(at path: String, root: AXUIElement) -> AXUIElement {
    var parts = path.split(separator: "/").map(String.init)
    guard let first = parts.first, first.hasPrefix("w"), let windowIndex = Int(first.dropFirst()) else {
        fail("a path starts with a window, like w0/3/1")
    }
    parts.removeFirst()
    let windows = (attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? []
    guard windowIndex < windows.count else { fail("\(appName) has no window \(windowIndex)") }
    var current = windows[windowIndex]
    for part in parts {
        let kids = children(current)
        guard let index = Int(part), index < kids.count else { fail("nothing at \(path) (stopped at \(part))") }
        current = kids[index]
    }
    return current
}

func see(_ options: Options) {
    let (_, root) = logic()
    let started = Date()
    if let under = options.under {
        walk(element(at: under, root: root), under, 0, options)
    } else {
        let windows = (attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? []
        if windows.isEmpty { print("\(appName) shows no window (it may be hidden, or have no project open)"); if let asked = systemQuestion() { print(asked) } }
        for (index, window) in windows.enumerated() { walk(window, "w\(index)", 0, options) }
    }
    let seconds = String(format: "%.2f", Date().timeIntervalSince(started))
    print("— \(printed) lines of \(visited) controls read in \(seconds) s" + (printed >= options.max ? " (stopped at --max \(options.max))" : ""))
    longLists.sorted().forEach { print("— \($0)") }
}

/// A menu row's shortcut as the menu draws it: "⇧⌘R". The modifier number is Carbon's: bit 0 shift, 1 option, 2 control, 3 "no command".
func menuKey(_ item: AXUIElement, _ key: String) -> String {
    let mods = (attribute(item, "AXMenuItemCmdModifiers") as? Int) ?? 0
    return (mods & 4 != 0 ? "⌃" : "") + (mods & 2 != 0 ? "⌥" : "") + (mods & 1 != 0 ? "⇧" : "") + (mods & 8 == 0 ? "⌘" : "") + key
}

func menus(_ arguments: [String]) {
    var under: String?
    var name: String?
    var withIds = false
    var index = 0
    while index < arguments.count {
        if arguments[index] == "--under", index + 1 < arguments.count { under = arguments[index + 1].lowercased(); index += 1 }
        else if arguments[index] == "--name", index + 1 < arguments.count { name = arguments[index + 1].lowercased(); index += 1 }
        else if arguments[index] == "--ids" { withIds = true }
        else { fail("unknown option \(arguments[index])") }
        index += 1
    }
    let (_, root) = logic()
    guard let rawBar = attribute(root, kAXMenuBarAttribute), CFGetTypeID(rawBar) == AXUIElementGetTypeID() else { fail("\(appName)'s menu bar did not read") }
    // swiftlint:disable:next force_cast
    let bar = rawBar as! AXUIElement
    var count = 0
    func rows(_ menuHolder: AXUIElement, _ trail: [String]) {
        for menu in children(menuHolder) {
            for item in children(menu) {
                guard let title = text(attribute(item, kAXTitleAttribute)) else { continue }
                let path = trail + [title]
                let enabled = (attribute(item, kAXEnabledAttribute) as? Bool) ?? true
                let key = text(attribute(item, "AXMenuItemCmdChar"))
                let mark = text(attribute(item, "AXMenuItemMarkChar"))
                let hasSubmenu = !children(item).isEmpty
                let joined = path.joined(separator: " > ")
                if name == nil || joined.lowercased().contains(name!) {
                    count += 1
                    var out = joined
                    if let key { out += "   (key \(menuKey(item, key)))" }
                    if withIds, let id = text(attribute(item, kAXIdentifierAttribute)), !id.isEmpty { out += "   #\(id)" }
                    if let mark { out += "   [\(mark)]" }
                    if !enabled { out += "   (greyed)" }
                    if hasSubmenu { out += "   ▸" }
                    print(out)
                }
                if hasSubmenu && path.count < 4 { rows(item, path) }
            }
        }
    }
    for barItem in children(bar).dropFirst() {   // the Apple menu is left out
        guard let title = text(attribute(barItem, kAXTitleAttribute)) else { continue }
        if let under, title.lowercased() != under { continue }
        rows(barItem, [title])
    }
    print("— \(count) menu rows")
}

/// True while the Mac's screen is locked. Logic then reports no windows at all, which looks
/// like "no project open" but is not.
func screenLocked() -> Bool {
    guard let session = CGSessionCopyCurrentDictionary() as? [String: Any] else { return false }
    return (session["CGSSessionScreenIsLocked"] as? Bool) ?? false
}

func whereIsLogic() {
    let (app, root) = logic()
    let windows = (attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? []
    print("\(appName) \(Bundle(url: app.bundleURL ?? URL(fileURLWithPath: "/"))?.infoDictionary?["CFBundleShortVersionString"] as? String ?? "?")"
        + ", \(app.isHidden ? "hidden" : "showing"), \(app.isActive ? "in front" : "not in front")")
    for (index, window) in windows.enumerated() {
        let (kind, name, _) = describe(window)
        let known = knownAlert(window).map { "  = \($0.name)" } ?? ""
        let sheets = children(window).filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXSheetRole as String) }.count
        // The file a document window shows, when the app says: a title can be shared, a path cannot.
        let file = (attribute(window, kAXDocumentAttribute) as? String).flatMap { URL(string: $0)?.path }.map { "  file \($0)" } ?? ""
        print("w\(index)  \(kind) \"\(name ?? "")\"  \(text(attribute(window, kAXSubroleAttribute)) ?? "")" + (sheets > 0 ? "  with \(sheets) sheet(s)" : "") + known + file)
    }
    if windows.isEmpty { print("no windows"); if let asked = systemQuestion() { print(asked) } }
    if screenLocked() { print("the Mac's screen is locked: \(appName) shows no windows until someone unlocks it") }
}

// MARK: - Finding one control by kind and name

struct Trouble: Error { let message: String }

struct Find {
    var kind: String?
    var name: String?
    var nameHas: String?
    /// The identifier the app's makers gave the control (AXIdentifier, shown by `see --ids`). It
    /// stays the same when the label changes with state or language. With an id, the control must
    /// carry it, and the name is asked only when several controls share the id.
    var id: String?
    var value: String?
    var selected: Bool?
    var scopes: [Find] = []
    /// What the control must directly contain (a Mixer strip is known by its name field: its own
    /// description can be stale or a row of numbers).
    var holds: [Find] = []
    /// A label the control stands to the right of, on the same row and under the same parent (a
    /// dialog's unnamed field is known by the text before it: "Start:"). At most one.
    var rightOf: [Find] = []
    var nth: Int?            // of several matches, the Nth by place on screen: top to bottom, then left to right
    var below: [Find] = []   // the control right under a uniquely found label, same parent
    var above: [Find] = []   // and right over it

    init() {}
    init(_ raw: [String: Any]) throws {
        let known: Set<String> = ["kind", "name", "name_has", "id", "value", "selected", "in", "holds", "right_of", "below", "above", "nth"]
        if let odd = raw.keys.first(where: { !known.contains($0) }) { throw Trouble(message: "a find has no \"\(odd)\"") }
        kind = raw["kind"] as? String
        name = raw["name"] as? String
        nameHas = raw["name_has"] as? String
        id = raw["id"] as? String
        value = raw["value"] as? String
        selected = raw["selected"] as? Bool
        scopes = try ((raw["in"] as? [[String: Any]]) ?? []).map(Find.init)
        // Never dropped when written the wrong way: the find would match more than its writer meant.
        if let given = raw["holds"], !(given is [[String: Any]]) { throw Trouble(message: "a find's \"holds\" is a list of finds: [{…}]") }
        if let given = raw["in"], !(given is [[String: Any]]) { throw Trouble(message: "a find's \"in\" is a list of finds: [{…}]") }
        for label in ["right_of", "below", "above"] where raw[label] != nil && !(raw[label] is [String: Any]) { throw Trouble(message: "a find's \"\(label)\" is one find: {…}") }
        holds = try ((raw["holds"] as? [[String: Any]]) ?? []).map(Find.init)
        if let label = raw["right_of"] as? [String: Any] { rightOf = [try Find(label)] }
        if let label = raw["below"] as? [String: Any] { below = [try Find(label)] }
        if let label = raw["above"] as? [String: Any] { above = [try Find(label)] }
        if let given = raw["nth"] {   // never dropped: without it a find could match another control
            guard let n = Int("\(given)"), n >= 1 else { throw Trouble(message: "nth is a whole number from 1, not \"\(given)\"") }
            nth = n
        }
        if kind == nil && name == nil && nameHas == nil && value == nil && id == nil { throw Trouble(message: "a find needs a kind, a name, an id or a value") }
    }

    var words: String {
        var out = kind ?? "control"
        if let name { out += " \"\(name)\"" }
        if let nameHas { out += " with \"\(nameHas)\" in its name" }
        if let id { out += " #\(id)" }
        if let value { out += " =\(value)" }
        if let selected { out += selected ? " (selected)" : " (not selected)" }
        if !holds.isEmpty { out += " holding " + holds.map(\.words).joined(separator: " and ") }
        if let label = rightOf.first { out += " right of " + label.words }
        if let label = below.first { out += " below " + label.words }
        if let label = above.first { out += " above " + label.words }
        if let n = nth { out += " (number \(n) from the top)" }
        if !scopes.isEmpty { out += " in " + scopes.map(\.words).joined(separator: " in ") }
        return out
    }

    func nameFits(_ itsName: String?) -> Bool {
        if let name, (itsName ?? "").caseInsensitiveCompare(name) != .orderedSame {
            // Logic adds ", mute" or ", solo" to a track's name (`Track 5 “Recorder”, mute`).
            let track = name.hasPrefix("Track ") && name.hasSuffix("”") && (itsName ?? "").lowercased().hasPrefix(name.lowercased() + ", ")
            // And ", muted" to a region's, on a muted track or while another track is on solo.
            let region = kind == "LayoutItem" && targetBundleID == "com.apple.logic10" && (itsName ?? "").caseInsensitiveCompare(name + ", muted") == .orderedSame
            // A send in a Mixer strip is labelled "Bus 3" but "B 20" and "B256": Logic shortens the longer ones.
            let send = kind == "Group" && targetBundleID == "com.apple.logic10" && name.hasPrefix("Bus ") && ["B " + name.dropFirst(4), "B" + name.dropFirst(4)].contains(itsName ?? "")
            if !track && !region && !send { return false }
        }
        if let nameHas, !(itsName ?? "").lowercased().contains(nameHas.lowercased()) { return false }
        return true
    }

    func fits(_ node: Node) -> Bool {
        if let kind, node.kind.caseInsensitiveCompare(kind) != .orderedSame { return false }
        if let id { if node.id != id { return false } } else if !nameFits(node.name) { return false }
        if let value, !sameValue(node.value ?? "", value) { return false }
        if let selected, node.selected != selected { return false }
        return true
    }
}

/// What a knob says, as a number and its unit: "-12.1", "0.0 dB", "2.1:1", "1.2 kHz", "-∞ dB".
func saidNumber(_ said: String) -> (number: Double, unit: String)? {
    let plain = said.replacingOccurrences(of: "−", with: "-").trimmingCharacters(in: .whitespaces)
    if plain.hasPrefix("-∞") { return (-Double.infinity, plain.dropFirst(2).trimmingCharacters(in: .whitespaces)) }
    let digits = plain.prefix { "+-.0123456789".contains($0) }
    if plain.dropFirst(digits.count).hasPrefix("/") { return nil }      // a note length, "1/4": a word, not a one
    return Double(digits).map { ($0, plain.dropFirst(digits.count).trimmingCharacters(in: .whitespaces)) }
}
func unitSize(_ unit: String) -> Double { ["khz": 1000, "s": 1000, "sec": 1000][unit.lowercased()] ?? 1 }
func unitFamily(_ unit: String) -> String { ["khz": "hz", "s": "ms", "sec": "ms"][unit.lowercased()] ?? unit.lowercased() }

/// A checkbox shows 0 or 1 and a mute or solo button "off" or "on": either spelling means the same.
func switchState(_ v: String) -> Bool? { ["1", "on"].contains(v.lowercased()) ? true : ["0", "off"].contains(v.lowercased()) ? false : nil }
func sameValue(_ a: String, _ b: String) -> Bool {
    if let x = switchState(a), let y = switchState(b) { return x == y }
    return a.caseInsensitiveCompare(b) == .orderedSame
}

let searchAttributes = [kAXRoleAttribute, kAXTitleAttribute, kAXDescriptionAttribute, kAXValueAttribute, kAXSelectedAttribute, kAXChildrenAttribute, kAXIdentifierAttribute] as [String]

typealias Found = (path: String, element: AXUIElement)

/// What one reading of the window found. A recipe asks many questions about the same window:
/// it is read once and the answers are reused until something is done to Logic (every act
/// forgets the reading), a wait asks again, or the reading is more than a second old.
final class Node {
    let path: String, element: AXUIElement, kind: String, name: String?, value: String?, selected: Bool, id: String?
    private let childElements: [AXUIElement]
    private let depth: Int
    /// The controls inside this one, read only when somebody looks: a find that names its place
    /// never reads the rest of the window (the Browser alone can hold ten thousand controls).
    lazy var kids: [Node] = depth >= 40 ? [] : shown(childElements, of: element).map { Node("\(path)/\($0.offset)", $0.element, depth + 1) }
    init(_ path: String, _ element: AXUIElement, _ depth: Int) {
        let read = several(element, searchAttributes)
        let role = (read[0] as? String) ?? "?"
        self.path = path
        self.element = element
        self.depth = depth
        kind = role.hasPrefix("AX") ? String(role.dropFirst(2)) : role
        name = text(read[1]) ?? text(read[2])
        value = text(read[3])
        selected = (read[4] as? Bool) ?? false
        childElements = (read[5] as? [AXUIElement]) ?? []
        id = (read[6] as? String).flatMap { $0.isEmpty ? nil : $0 }
        controlsRead += 1
    }
}

var controlsRead = 0

var reading: (at: Date, windows: [Node])?
func forgetReading() { reading = nil; longLists = [] }

/// Which windows a find looks in. With --project: only windows whose title contains that
/// text (another window, like the Sound Library while it downloads, can answer very slowly or
/// not at all, and is nobody's business in a project step). With --any-window, or with no
/// project given: all of them. With --in-dialog: only open dialogs and sheets.
var projectText: String?
var anyWindow = false
/// Set by --no-project (a step's "no_project": true): see refusal.
var noProject = false

func windowsRead() -> [Node] {
    if let reading, Date().timeIntervalSince(reading.at) < 1 { return reading.windows }
    let (_, root) = logic()
    var windows: [Node] = []
    for (index, window) in ((attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? []).enumerated() {
        let path = "w\(index)"
        if dialogOnly {
            let subrole = (attribute(window, kAXSubroleAttribute) as? String) ?? ""
            if subrole == (kAXDialogSubrole as String) || subrole == (kAXSystemDialogSubrole as String) {
                windows.append(Node(path, window, 0))
            } else {
                for (at, child) in children(window).enumerated() where (attribute(child, kAXRoleAttribute) as? String) == (kAXSheetRole as String) {
                    windows.append(Node("\(path)/\(at)", child, 0))
                }
            }
        } else if anyWindow || projectText == nil || (text(attribute(window, kAXTitleAttribute)) ?? "").lowercased().contains(projectText!.lowercased()) {
            windows.append(Node(path, window, 0))
        }
    }
    reading = (Date(), windows)
    return windows
}

/// For a place ("in"): the matches nearest the top, level by level, reading no deeper than
/// the level where the first one is found. A place of the same description further down
/// (inside another panel) is not looked for: the nearest one is the one meant.
func searchNearest(_ roots: [Node], _ find: Find) -> [Node] {
    var level = roots
    var depth = 0
    while !level.isEmpty && depth < 40 {
        let hits = level.filter { find.fits($0) }
        if !hits.isEmpty { return hits }
        level = level.flatMap(\.kids)
        depth += 1
    }
    return []
}

func search(_ roots: [Node], _ find: Find) -> [Node] {
    var out: [Node] = []
    func go(_ node: Node) {
        if find.fits(node) { out.append(node) }
        node.kids.forEach(go)
    }
    roots.forEach(go)
    return out
}

func windowsOfLogic() -> [Found] {
    let (_, root) = logic()
    return ((attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? []).enumerated().map { ("w\($0.offset)", $0.element) }
}

func oneLine(_ found: Found) -> String {
    let (kind, name, value) = describe(found.element)
    return "\(found.path)  \(kind)" + (name.map { " \"\($0)\"" } ?? "") + (value.map { " =\($0.prefix(40))" } ?? "")
}

/// Set by --in-dialog (a step's "in_dialog": true): the step is meant for an open sheet or
/// dialog. Acting is then allowed while one shows, and only controls inside one can be found.
var dialogOnly = false

var labelNotes: Set<String> = []

/// Keeps the hits that hold what the find says they hold and stand right of its label.
func narrowed(_ hits: [Node], _ find: Find, in roots: [Node]) throws -> [Node] {
    var hits = hits
    if find.id != nil {
        // Several controls share the identifier: the name decides among them. A single one is taken
        // whatever it is labelled now, and the difference is said and logged, never passed over.
        if hits.count > 1 { hits = hits.filter { find.nameFits($0.name) } }
        else if let only = hits.first, !find.nameFits(only.name) {
            let said = "\(find.words) is now labelled \"\(only.name ?? "")\"; found by its identifier"
            FileHandle.standardError.write(("note: " + said + "\n").data(using: .utf8)!)
            if !labelNotes.contains(said) { labelNotes.insert(said); log("note  " + said) }
        }
    }
    var out = hits.filter { node in find.holds.allSatisfy { h in node.kids.contains { h.fits($0) } } }
    if var label = find.rightOf.first {
        label.scopes = []
        let labels = try narrowed(search(roots, label), label, in: roots)      // the label may say "nth" too: an equaliser has a "Frequency:" for each band
        guard labels.count == 1, let place = frame(labels[0].element) else { throw Trouble(message: "the label \(label.words) matched \(labels.count) controls") }
        func parent(_ path: String) -> String { path.split(separator: "/").dropLast().joined(separator: "/") }
        out = out.filter { hit in
            parent(hit.path) == parent(labels[0].path) && (frame(hit.element).map { abs($0.midY - place.midY) <= 12 && $0.minX >= place.maxX - 4 } ?? false)
        }
        // The field after a label is the nearest one to its right.
        if let nearest = out.compactMap({ frame($0.element)?.minX }).min() { out = out.filter { frame($0.element)?.minX == nearest } }
    }
    for (over, given) in [(false, find.below.first), (true, find.above.first)] {
        guard var label = given else { continue }
        label.scopes = []
        let labels = search(roots, label)
        guard labels.count == 1, let place = frame(labels[0].element) else { throw Trouble(message: "the label \(label.words) matched \(labels.count) controls") }
        func parent(_ path: String) -> String { path.split(separator: "/").dropLast().joined(separator: "/") }
        func gap(_ hit: Node) -> CGFloat? { frame(hit.element).map { over ? place.minY - $0.maxY : $0.minY - place.maxY } }
        out = out.filter { hit in
            parent(hit.path) == parent(labels[0].path) && (gap(hit) ?? -100) >= -4 && (frame(hit.element).map { $0.maxX > place.minX && $0.minX < place.maxX } ?? false)
        }
        if let nearest = out.compactMap(gap).min() { out = out.filter { gap($0) == nearest } }
    }
    if let n = find.nth {
        // Stated by the recipe, not guessed: the matches in reading order on screen.
        let placed = out.compactMap { node in frame(node.element).map { (node, $0) } }.sorted { ($0.1.minY, $0.1.minX) < ($1.1.minY, $1.1.minX) }
        out = n >= 1 && n <= placed.count ? [placed[n - 1].0] : []
    }
    return out
}

/// Exactly one control, or a failure that says what was there instead.
func resolve(_ find: Find) throws -> Found {
    var roots = windowsRead()
    if dialogOnly && roots.isEmpty { throw Trouble(message: "--in-dialog was given and \(appName) shows no dialog or sheet") }
    if roots.isEmpty { throw Trouble(message: "no window of \(appName)'s has \"\(projectText ?? "")\" in its title" + elsewhere(windowsOfLogic().isEmpty)) }
    for scope in find.scopes.reversed() {   // outermost is written last: "X in A in B"
        var plain = scope
        plain.scopes = []
        // A place known by what it holds or by its label is looked for everywhere, not only at the
        // nearest level that has controls of its kind (those may be other cells, in a sidebar).
        let hits = try narrowed(plain.holds.isEmpty && plain.rightOf.isEmpty && plain.below.isEmpty && plain.above.isEmpty && plain.nth == nil ? searchNearest(roots, plain) : search(roots, plain), plain, in: roots)
        guard hits.count == 1 else {
            throw Trouble(message: "the place \(plain.words) matched \(hits.count) controls" + list(hits.map { ($0.path, $0.element) }))
        }
        roots = hits
    }
    var plain = find
    plain.scopes = []
    let before = controlsRead, searchStarted = Date()
    // A window is found among the windows themselves, without reading what is in them.
    let hits = plain.kind?.lowercased() == "window" && find.scopes.isEmpty
        ? roots.filter { plain.fits($0) }
        : try narrowed(search(roots, plain), plain, in: roots)
    note("find \(find.words): \(controlsRead - before) controls newly read in \(Int(Date().timeIntervalSince(searchStarted) * 1000)) ms")
    guard hits.count == 1 else {
        // A toolbar in a narrow window keeps the buttons that do not fit behind one pop-up, and they are then no controls at all.
        var overflow = Find(); overflow.kind = "PopUpButton"; overflow.name = "more toolbar items"
        let hidden = hits.isEmpty && !find.scopes.isEmpty && find.scopes[0].kind?.lowercased() == "toolbar" && !search(roots, overflow).isEmpty
        throw Trouble(message: "\(find.words) matched \(hits.count) controls" + (hidden ? ". It may be one of the buttons this toolbar hides behind \"more toolbar items\": make the window wider" : "") + (hits.isEmpty ? longLists.sorted().map { " (\($0))" }.joined() : "") + list(hits.map { ($0.path, $0.element) }))
    }
    return (hits[0].path, hits[0].element)
}

func list(_ hits: [Found]) -> String {
    hits.isEmpty ? "" : ":\n" + hits.prefix(8).map { "    " + oneLine($0) }.joined(separator: "\n")
}

// MARK: - The guards on acting

/// Look-only: while this file exists (or HANDS_LOOK_ONLY=1) the tool reads and never acts.
/// The folder's earlier name, from when the tool was only for Logic, is still honoured.
let lookOnlyMarker = NSHomeDirectory() + "/Library/Application Support/AbleHands/look-only"
let logPath = NSHomeDirectory() + "/Library/Logs/AbleHands/hands.log"
func lookOnly() -> Bool {
    let env = ProcessInfo.processInfo.environment
    return FileManager.default.fileExists(atPath: lookOnlyMarker) || env["HANDS_LOOK_ONLY"] == "1"
}

func log(_ message: String) {
    forgetReading()   // something was done (or refused): what was read may no longer hold
    let folder = (logPath as NSString).deletingLastPathComponent
    try? FileManager.default.createDirectory(atPath: folder, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
    let stamp = ISO8601DateFormatter.string(from: Date(), timeZone: .current, formatOptions: [.withInternetDateTime])
    let data = Data("\(stamp)  \(message)\n".utf8)
    if let handle = FileHandle(forWritingAtPath: logPath) {
        handle.seekToEndOfFile()
        handle.write(data)
        handle.closeFile()
    } else {
        FileManager.default.createFile(atPath: logPath, contents: data, attributes: [.posixPermissions: 0o600])
    }
}

/// Alerts the tool knows by their exact words and may answer itself, each with the one button
/// it presses. Only these; any other dialog still stops everything.
let knownAlerts: [(name: String, says: String, button: String)] = [
    // Logic's audio device has gone (AirPods disconnected…); OK accepts the fallback Logic has already made.
    ("the audio interface alert", "The last selected audio interface is not available.", "OK"),
    // A new audio device has appeared (AirPods, a phone's microphone). The user wants Logic to stay on
    // the device it has (decided 2026-12-21), so the answer is always Don’t Use. The text goes on with
    // the device's name: it is known by how it starts.
    ("the use-this-audio-device question", "Do you want to use the audio device ", "Don’t Use"),
]

/// The name of the known alert this window is, if it is one.
func knownAlert(_ window: AXUIElement) -> (name: String, button: AXUIElement)? {
    guard targetBundleID == logicBundleID else { return nil }   // the known alerts are Logic's
    let kids = children(window)
    let texts = kids.filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXStaticTextRole as String) }.compactMap { text(attribute($0, kAXValueAttribute)) }
    for alert in knownAlerts where texts.contains(where: { $0.hasPrefix(alert.says) }) {
        let buttons = kids.filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXButtonRole as String) && text(attribute($0, kAXTitleAttribute)) == alert.button }
        if buttons.count == 1 { return (alert.name, buttons[0]) }
    }
    return nil
}

/// Answers any known alert that is open (never while look-only is on). True if one was answered.
/// Called before every step and again when a step fails: on this Mac the audio interface alert
/// comes up at any moment and makes Logic slow or deaf to what is asked of it.
@discardableResult
func answerKnownAlerts() -> Bool {
    if lookOnly() { return false }
    var answered = false
    for window in windowsOfLogic() {
        let subrole = attribute(window.element, kAXSubroleAttribute) as? String
        guard subrole == (kAXDialogSubrole as String) || subrole == (kAXSystemDialogSubrole as String), let alert = knownAlert(window.element) else { continue }
        guard AXUIElementPerformAction(alert.button, kAXPressAction as CFString) == .success else { continue }
        _ = waitFor(3, { !windowsOfLogic().contains { CFEqual($0.element, window.element) } })
        log("did  answered \(alert.name) with its one known button")
        FileHandle.standardError.write(Data("note: \(alert.name) was open; answered it and went on\n".utf8))
        answered = true
    }
    return answered
}

/// Why acting is not allowed right now, or nil when it is.
/// The verb and target of the step being run.
var currentVerb = ""
var currentTarget = ""
/// True while a dialog of the app asks whether to save the changes to a document.
func saveQuestionIsUp() -> Bool {
    for window in windowsOfLogic() where (attribute(window.element, kAXSubroleAttribute) as? String) == (kAXDialogSubrole as String) {
        let texts = children(window.element).filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXStaticTextRole as String) }.compactMap { text(attribute($0, kAXValueAttribute)) }
        if texts.contains(where: { $0.hasPrefix("Do you want to save the changes made to the document") }) { return true }
    }
    return false
}
/// macOS lists an app's windows only for the desktop on screen: a full-screen window left behind reads as no window.
/// What macOS itself is asking on the screen (may this app read that folder?), or nil. An app waits for the answer and
/// can show no windows until then. It is only read here: such a question is for the person at the Mac, and nothing presses it.
/// Only a question that names this app: another app's does not hold this one up.
func systemQuestion() -> String? {
    let names = [appName] + NSRunningApplication.runningApplications(withBundleIdentifier: targetBundleID).flatMap { [$0.localizedName, $0.bundleURL?.deletingPathExtension().lastPathComponent].compactMap { $0 } }
    for app in NSRunningApplication.runningApplications(withBundleIdentifier: "com.apple.UserNotificationCenter") {
        let root = AXUIElementCreateApplication(app.processIdentifier); AXUIElementSetMessagingTimeout(root, 1)
        for window in (attribute(root, kAXWindowsAttribute) as? [AXUIElement]) ?? [] {
            let said = children(window).filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXStaticTextRole as String) }.compactMap { text(attribute($0, kAXValueAttribute)) }.filter { !$0.isEmpty }
            if let first = said.first, names.contains(where: { !$0.isEmpty && first.contains($0) }) { return "macOS is asking something that only the person at the Mac should answer: \(first)" }
        }
    }
    return nil
}
func elsewhere(_ none: Bool) -> String { if none, let asked = systemQuestion() { return ". " + asked }; return none ? ". A window in full screen or on another desktop is seen only while that desktop is on screen" : "" }
func refusal(project: String?, inDialog: Bool = false) -> String? {
    if lookOnly() { return "look-only is on" }      // no exceptions: look-only only looks (the user's ruling, 2026-12-22)
    if screenLocked() { return "the Mac's screen is locked (\(appName) shows no windows until it is unlocked)" }
    let windows = windowsOfLogic()
    if windows.isEmpty, let asked = systemQuestion() { return asked }
    // "no_project" (--no-project): for the steps that open or create a project. Allowed only
    // while Logic has no project window at all; the project text is then not asked for.
    if noProject {
        let open = windows.filter { (attribute($0.element, kAXSubroleAttribute) as? String) == (kAXStandardWindowSubrole as String) }.compactMap { describe($0.element).name }
        guard open.isEmpty else { return "--no-project was given but \(appName) has a window open (\(open.joined(separator: ", ")))" }
        guard windows.isEmpty || inDialog else { return "--no-project was given but \(appName) shows a dialog or panel" }   // with --in-dialog the act is aimed at that dialog (an app starting up with a notice and no project yet)
        return nil
    }
    guard let project, !project.isEmpty else { return "no --project was given (text that must be in the project window's title)" }
    for window in windows where !inDialog {
        let role = attribute(window.element, kAXRoleAttribute) as? String
        let subrole = attribute(window.element, kAXSubroleAttribute) as? String
        if subrole == (kAXDialogSubrole as String) || subrole == (kAXSystemDialogSubrole as String) {
            // Ableton Live reports its main window as a dialog: a "dialog" with the project's name
            // in its title and a full control bar is the project window, not a question.
            if targetBundleID == "com.ableton.live", (describe(window.element).name ?? "").lowercased().contains(project.lowercased()),
               (attribute(window.element, kAXSizeAttribute).flatMap { v -> CGSize? in var z = CGSize.zero; return AXValueGetValue(v as! AXValue, .cgSize, &z) ? z : nil }?.width ?? 0) > 700 { continue }
            guard let alert = knownAlert(window.element) else {
                let title = describe(window.element).name ?? ""
                return "\(appName) shows a dialog" + (title.isEmpty ? "" : " (\(title))")
            }
            // A known, harmless alert: answer it, say so, and look again.
            guard AXUIElementPerformAction(alert.button, kAXPressAction as CFString) == .success,
                  waitFor(3, { !windowsOfLogic().contains { CFEqual($0.element, window.element) } }) else {
                return "\(alert.name) is open and did not close"
            }
            log("did  answered \(alert.name) with its one known button")
            FileHandle.standardError.write(Data("note: \(alert.name) was open; answered it and went on\n".utf8))
            return refusal(project: project, inDialog: inDialog)
        }
        if children(window.element).contains(where: { (attribute($0, kAXRoleAttribute) as? String) == (kAXSheetRole as String) }) || role == (kAXSheetRole as String) {
            return "\(appName) shows a sheet"
        }
    }
    let titles = windows.compactMap { describe($0.element).name }
    guard titles.contains(where: { $0.lowercased().contains(project.lowercased()) }) else {
        return "no window title contains \"\(project)\" (open: \(titles.joined(separator: ", ")))" + elsewhere(titles.isEmpty)
    }
    return nil
}

/// Menu rows act on the app's main window, whatever --project names. With two documents open the one
/// asked for may be behind: nil when the main window is the project's, or when only one document is open.
func wrongMainWindow(_ project: String?) -> String? {
    guard let project, !noProject else { return nil }
    let windows = windowsOfLogic().map(\.element)
    let files = Set(windows.compactMap { attribute($0, kAXDocumentAttribute) as? String })
    let titles = windows.filter { (attribute($0, kAXSubroleAttribute) as? String) == (kAXStandardWindowSubrole as String) }
    // Logic and Live have windows that are no documents (plug-ins, the Mixer): there only files count.
    let single = ["com.apple.logic10", "com.ableton.live"].contains(targetBundleID)
    guard files.count > 1 || (!single && titles.count > 1) else { return nil }
    guard let main = windows.first(where: { (attribute($0, kAXMainAttribute) as? Bool) == true }) else { return nil }
    let name = describe(main).name ?? ""
    return name.lowercased().contains(project.lowercased()) ? nil : "several documents are open, and a menu row would act on \"\(name)\", not on \"\(project)\": raise that window first"
}

/// Why a real mouse press at `point` would not land in Logic, or nil when it would.
/// The topmost window there must be Logic's. The Dock and the Window Server keep see-through
/// layers over the whole screen (the pointer, the menu bar, the Dock's own layer); those are
/// passed over only when macOS itself, asked what is at the point, answers with a Logic control.
func notLogicAt(_ point: CGPoint, _ app: NSRunningApplication) -> String? {
    var systemHit: AXUIElement?
    var hitPid: pid_t = 0
    let systemSaysLogic = AXUIElementCopyElementAtPosition(AXUIElementCreateSystemWide(), Float(point.x), Float(point.y), &systemHit) == .success
        && systemHit.map { AXUIElementGetPid($0, &hitPid) == .success && hitPid == app.processIdentifier } == true
    let windows = (CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]]) ?? []
    let top = windows.first { info in
        guard let raw = info[kCGWindowBounds as String] as? [String: CGFloat], (info[kCGWindowAlpha as String] as? Double ?? 1) > 0,
              CGRect(x: raw["X"] ?? 0, y: raw["Y"] ?? 0, width: raw["Width"] ?? 0, height: raw["Height"] ?? 0).contains(point) else { return false }
        let owner = info[kCGWindowOwnerName as String] as? String ?? ""
        let layer = (info[kCGWindowLayer as String] as? Int) ?? 0
        if systemSaysLogic && layer > 0 && (owner == "Dock" || owner == "Window Server") { return false }
        return true
    }
    if (top?[kCGWindowOwnerPID as String] as? pid_t) == app.processIdentifier { return nil }
    return "the window on top at its place belongs to \(top?[kCGWindowOwnerName as String] as? String ?? "nothing"), not \(appName)"
}

// MARK: - The one real click

/// Some of Logic's pop-ups ignore an Accessibility press and open only for a real mouse click.
/// This is the only place the tool sends one. It is sent only when all of this holds, checked
/// immediately before: Logic is the app in front, the topmost window at the point is Logic's,
/// and the control Logic itself reports at the point is the very control that was found.
func aimedClick(_ target: AXUIElement, _ what: String) throws {
    let (app, root) = logic()
    guard app.isActive else { throw Trouble(message: "\(what) needs a real click, and \(appName) is not in front") }
    var point: CGPoint
    if let raw = attribute(target, "AXActivationPoint"), CFGetTypeID(raw) == AXValueGetTypeID() {
        point = .zero
        // swiftlint:disable:next force_cast
        AXValueGetValue(raw as! AXValue, .cgPoint, &point)
    } else if let box = frame(target), box.width > 2, box.height > 2 {
        point = CGPoint(x: box.midX, y: box.midY)
    } else { throw Trouble(message: "\(what) has no place on screen") }
    if let why = notLogicAt(point, app) { throw Trouble(message: "\(what): \(why)") }
    var hit: AXUIElement?
    guard AXUIElementCopyElementAtPosition(root, Float(point.x), Float(point.y), &hit) == .success, var walker = hit else {
        throw Trouble(message: "\(what): \(appName) reports no control at its place")
    }
    var same = CFEqual(walker, target)
    for _ in 0..<3 where !same {
        guard let parent = attribute(walker, kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else { break }
        // swiftlint:disable:next force_cast
        walker = parent as! AXUIElement
        same = CFEqual(walker, target)
    }
    guard same else { throw Trouble(message: "\(what): another control is at its place") }
    let before = CGEvent(source: nil)?.location
    let source = CGEventSource(stateID: .hidSystemState)
    for kind in [CGEventType.leftMouseDown, .leftMouseUp] {
        CGEvent(mouseEventSource: source, mouseType: kind, mouseCursorPosition: point, mouseButton: .left)?.post(tap: .cghidEventTap)
        usleep(60_000)
    }
    log("did  REAL CLICK at \(Int(point.x)),\(Int(point.y)) on \(what)")
    if let before { CGWarpMouseCursorPosition(before) }
}

// MARK: - Menus that Accessibility cannot see

/// Some of Logic's menus (the Track inspector's pop-ups) open only while the mouse is held and
/// are invisible to Accessibility. For those the tool captures the menu's own window, reads its
/// rows with the Mac's built-in text reading (Vision, on this Mac only), and releases on the row
/// whose text is the wanted one. The picture stays in memory and is dropped at once.
struct SeenRow { let text: String; let point: CGPoint }

final class Box<T> { var value: T?; }

/// A picture of one rectangle of the screen (screen points), at two pixels per point.
func capture(_ bounds: CGRect) throws -> CGImage {
    let box = Box<Result<CGImage, Error>>()
    Task.detached {
        do {
            let content = try await SCShareableContent.excludingDesktopWindows(false, onScreenWindowsOnly: true)
            guard let display = content.displays.first(where: { $0.frame.contains(bounds.origin) }) else { throw Trouble(message: "the menu's display was not found") }
            let configuration = SCStreamConfiguration()
            configuration.showsCursor = false
            configuration.width = Int(bounds.width * 2)
            configuration.height = Int(bounds.height * 2)
            configuration.sourceRect = bounds.offsetBy(dx: -display.frame.minX, dy: -display.frame.minY)
            let filter = SCContentFilter(display: display, excludingWindows: [])
            box.value = .success(try await SCScreenshotManager.captureImage(contentFilter: filter, configuration: configuration))
        } catch { box.value = .failure(error) }
    }
    let end = Date().addingTimeInterval(4)
    while box.value == nil && Date() < end { RunLoop.main.run(until: Date().addingTimeInterval(0.02)) }
    switch box.value {
    case .success(let image): return image
    case .failure(let error): throw Trouble(message: "the screen could not be captured: \((error as? Trouble)?.message ?? error.localizedDescription)")
    case nil: throw Trouble(message: "capturing the screen took too long")
    }
}

func pixels(_ image: CGImage) -> [UInt8]? {
    var out = [UInt8](repeating: 0, count: image.width * image.height * 4)
    guard let context = CGContext(data: &out, width: image.width, height: image.height, bitsPerComponent: 8, bytesPerRow: image.width * 4,
                                  space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
    context.draw(image, in: CGRect(x: 0, y: 0, width: image.width, height: image.height))
    return out
}

/// The menu's window is larger than the menu drawn in it, and the rest shows what lies behind.
/// The menu itself is the part of the picture that changed when it opened (pixels, top-left origin).
func changedPart(before: CGImage, after: CGImage) -> CGRect? {
    guard before.width == after.width, before.height == after.height, let old = pixels(before), let new = pixels(after) else { return nil }
    let width = after.width, height = after.height
    var columns = [Int](repeating: 0, count: width), changed = [Bool](repeating: false, count: width * height)
    for y in 0..<height {
        for x in 0..<width {
            let at = (y * width + x) * 4
            if abs(Int(old[at]) - Int(new[at])) + abs(Int(old[at + 1]) - Int(new[at + 1])) + abs(Int(old[at + 2]) - Int(new[at + 2])) > 24 {
                changed[y * width + x] = true
                columns[x] += 1
            }
        }
    }
    // The widest run of columns, and then of rows inside it, where most pixels changed.
    func run(_ counts: [Int]) -> Range<Int>? {
        guard let most = counts.max(), most > 20 else { return nil }
        var best: Range<Int>?, start: Int?
        for (index, count) in (counts + [0]).enumerated() {
            if count * 2 > most { if start == nil { start = index } } else if let from = start {
                if best == nil || index - from > best!.count { best = from..<index }
                start = nil
            }
        }
        return best
    }
    guard let across = run(columns) else { return nil }
    var rows = [Int](repeating: 0, count: height)
    for y in 0..<height { for x in across where changed[y * width + x] { rows[y] += 1 } }
    guard let down = run(rows) else { return nil }
    return CGRect(x: across.lowerBound, y: down.lowerBound, width: across.count, height: down.count)
}

/// With HANDS_DEBUG=1 the held-menu reader says on stderr what it found. With HANDS_SAVE=FOLDER
/// it also writes the menu's picture there (only ever asked for by the person at the Mac).
let debugging = ProcessInfo.processInfo.environment["HANDS_DEBUG"] == "1"
func note(_ message: String) { if debugging { FileHandle.standardError.write(Data(("  · " + message + "\n").utf8)) } }

func examine(_ image: CGImage, _ label: String) {
    guard debugging else { return }
    let width = image.width, height = image.height
    var pixels = [UInt8](repeating: 0, count: width * height * 4)
    guard let context = CGContext(data: &pixels, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4,
                                  space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return }
    context.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
    var sum = 0.0, squares = 0.0, alpha = 0.0
    let count = Double(width * height)
    for index in stride(from: 0, to: pixels.count, by: 4) {
        let light = (Double(pixels[index]) + Double(pixels[index + 1]) + Double(pixels[index + 2])) / 3
        sum += light; squares += light * light; alpha += Double(pixels[index + 3])
    }
    let mean = sum / count
    note("\(label): \(width)×\(height) px, brightness \(Int(mean)) of 255, spread \(Int((squares / count - mean * mean).squareRoot())), opacity \(Int(alpha / count)) of 255")
    if let folder = ProcessInfo.processInfo.environment["HANDS_SAVE"], !folder.isEmpty,
       let data = NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:]) {
        let file = folder + "/menu-\(label).png"
        try? data.write(to: URL(fileURLWithPath: file))
        note("saved \(file)")
    }
}

/// Text rows of a picture, each with the screen point at its middle (`bounds` = where the picture sits on screen).
func readRows(_ image: CGImage, bounds: CGRect) throws -> [SeenRow] {
    // Lone digits are the hard case, and no single reading gets every row of a dark menu. The
    // picture is read three ways: with its colours turned round (dark text on light, the one
    // that proved right on Logic 13's menus), enlarged, and as it is. A later reading only
    // fills places where the earlier ones saw nothing.
    func redrawn(scale: Int, turned: Bool) -> CGImage? {
        let width = image.width * scale, height = image.height * scale
        guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                                      bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return nil }
        let all = CGRect(x: 0, y: 0, width: width, height: height)
        context.interpolationQuality = .high
        context.draw(image, in: all)
        if turned {
            context.setBlendMode(.difference)
            context.setFillColor(CGColor(gray: 1, alpha: 1))
            context.fill(all)
        }
        return context.makeImage()
    }
    var rows: [SeenRow] = []
    for picture in [redrawn(scale: 1, turned: true), redrawn(scale: 2, turned: false), image] {
        guard let picture else { continue }
        for row in try readOnce(picture, bounds: bounds) where !rows.contains(where: { abs($0.point.y - row.point.y) < 8 && abs($0.point.x - row.point.x) < 40 }) {
            rows.append(row)
        }
    }
    return rows.sorted { $0.point.y < $1.point.y }
}

func readOnce(_ image: CGImage, bounds: CGRect) throws -> [SeenRow] {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    request.recognitionLanguages = ["en-US"]   // without this a lone "3" came back as a Cyrillic letter
    try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
    return (request.results ?? []).compactMap { seen in
        guard let best = seen.topCandidates(1).first else { return nil }
        let box = seen.boundingBox   // 0…1, measured from the bottom left
        var said = best.string.trimmingCharacters(in: .whitespaces)
        // The tick in front of the chosen row is read as a letter: it is not part of the row's text.
        for tick in ["v ", "V ", "✓ ", "√ "] where said.hasPrefix(tick) { said = String(said.dropFirst(2)) }
        // A lone digit can come back as a look-alike letter ("3" as Cyrillic "З"): if swapping
        // look-alikes makes the row a plain number, the number is what it says.
        let swapped = String(said.map { ["З": "3", "з": "3", "О": "0", "O": "0", "б": "6", "l": "1", "I": "1"][String($0)].map(Character.init) ?? $0 })
        if !swapped.isEmpty, swapped.allSatisfy(\.isNumber) { said = swapped }
        if ["AII", "AlI", "AIl"].contains(said) { said = "All" }
        return SeenRow(text: said,
                       point: CGPoint(x: bounds.minX + box.midX * bounds.width, y: bounds.minY + (1 - box.midY) * bounds.height))
    }
}

func logicMenuWindow(containing point: CGPoint, pid: pid_t) -> (id: CGWindowID, bounds: CGRect)? {
    for info in (CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]]) ?? [] {
        guard (info[kCGWindowOwnerPID as String] as? pid_t) == pid, ((info[kCGWindowLayer as String] as? Int) ?? 0) > 0,
              let raw = info[kCGWindowBounds as String] as? [String: CGFloat], let id = info[kCGWindowNumber as String] as? CGWindowID else { continue }
        let bounds = CGRect(x: raw["X"] ?? 0, y: raw["Y"] ?? 0, width: raw["Width"] ?? 0, height: raw["Height"] ?? 0)
        if bounds.contains(point) { return (id, bounds) }
    }
    return nil
}

func mouse(_ kind: CGEventType, _ point: CGPoint) {
    CGEvent(mouseEventSource: CGEventSource(stateID: .hidSystemState), mouseType: kind, mouseCursorPosition: point, mouseButton: .left)?.post(tap: .cghidEventTap)
}

/// Holds the pop-up's menu open, reads its rows, and releases on `wanted` (or, with nil, on
/// the spot it was opened at, which leaves the value as it was). Returns the rows it read.
func heldMenu(_ target: AXUIElement, _ what: String, choose wanted: String?) throws -> [SeenRow] {
    let (app, root) = logic()
    guard CGPreflightScreenCaptureAccess() else {
        throw Trouble(message: "reading a menu needs the Screen Recording permission for the app running this tool (System Settings > Privacy & Security > Screen & System Audio Recording)")
    }
    guard app.isActive else { throw Trouble(message: "\(what) opens only for a real mouse press, and \(appName) is not in front") }
    guard let box = frame(target), box.width > 60, box.height > 8 else { throw Trouble(message: "\(what) has no place on screen") }
    let start = CGPoint(x: box.maxX - 26, y: box.midY)   // the value side: the label side opens nothing
    var hit: AXUIElement?
    guard AXUIElementCopyElementAtPosition(root, Float(start.x), Float(start.y), &hit) == .success, var walker = hit else {
        throw Trouble(message: "\(what): \(appName) reports no control at its place")
    }
    note("at its place \(appName) reports: \(oneLine(("", walker)))")
    var same = CFEqual(walker, target)
    for _ in 0..<3 where !same {   // a part of the control (its text, its arrows) counts as the control
        guard let parent = attribute(walker, kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else { break }
        // swiftlint:disable:next force_cast
        walker = parent as! AXUIElement
        same = CFEqual(walker, target)
    }
    guard same else { throw Trouble(message: "\(what): another control is at its place (\(oneLine(("", hit!))))") }
    if let why = notLogicAt(start, app) { throw Trouble(message: "\(what): \(why)") }
    // The very first text reading after a build can take half a minute. It is done here, on a
    // blank picture, before the mouse goes down, so the menu is never held open waiting for it.
    let warmStarted = Date()
    if let blank = CGContext(data: nil, width: 64, height: 64, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                             bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)?.makeImage() {
        _ = try? readRows(blank, bounds: CGRect(x: 0, y: 0, width: 64, height: 64))
    }
    // The warm-up may have taken long: what was checked above is checked again.
    guard Date().timeIntervalSince(warmStarted) < 2 || (NSRunningApplication(processIdentifier: app.processIdentifier)?.isActive ?? false) else {
        throw Trouble(message: "\(what): \(appName) was no longer in front once the text reader was ready; run it again")
    }
    // The ordinary press may have opened the menu already, unseen by Accessibility. Then it is
    // read where it stands: holding the control down again would only take it away.
    if let open = logicMenuWindow(containing: start, pid: app.processIdentifier) {
        return try openMenu(open.bounds, start: start, what, choose: wanted)
    }
    // The screen as it is before the menu opens: what changes when it opens is the menu.
    var displayID: CGDirectDisplayID = 0, displayCount: UInt32 = 0
    guard CGGetDisplaysWithPoint(start, 1, &displayID, &displayCount) == .success, displayCount == 1 else { throw Trouble(message: "\(what) is on no display") }
    let screen = CGDisplayBounds(displayID)
    let screenBefore = try capture(screen)
    let before = CGEvent(source: nil)?.location
    mouse(.mouseMoved, start)
    usleep(120_000)
    mouse(.leftMouseDown, start)
    log("did  HELD PRESS at \(Int(start.x)),\(Int(start.y)) on \(what)")
    var releaseAt = start
    defer {
        mouse(.leftMouseUp, releaseAt)
        usleep(80_000)
        if let before { mouse(.mouseMoved, before) }   // a real move, so Logic does not leave a help tag behind
    }
    var menu: (id: CGWindowID, bounds: CGRect)?
    guard waitFor(1.5, { menu = logicMenuWindow(containing: start, pid: app.processIdentifier); return menu != nil }), let menu else {
        throw Trouble(message: "\(what) was pressed and no menu opened")
    }
    usleep(120_000)   // let the menu finish drawing
    if debugging {
        for info in (CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]]) ?? []
        where (info[kCGWindowOwnerPID as String] as? pid_t) == app.processIdentifier {
            let raw = info[kCGWindowBounds as String] as? [String: CGFloat] ?? [:]
            note("\(appName) window \(info[kCGWindowNumber as String] ?? "?") layer \(info[kCGWindowLayer as String] ?? "?") at \(Int(raw["X"] ?? 0)),\(Int(raw["Y"] ?? 0)) \(Int(raw["Width"] ?? 0))×\(Int(raw["Height"] ?? 0))")
        }
        note("taken as the menu: window \(menu.id) at \(Int(menu.bounds.minX)),\(Int(menu.bounds.minY)) \(Int(menu.bounds.width))×\(Int(menu.bounds.height))")
    }
    let whole = menu.bounds.intersection(screen)
    let picture = try capture(whole)
    examine(picture, "window")
    let factor = CGFloat(screenBefore.width) / screen.width
    guard let was = screenBefore.cropping(to: CGRect(x: (whole.minX - screen.minX) * factor, y: (whole.minY - screen.minY) * factor,
                                                     width: CGFloat(picture.width), height: CGFloat(picture.height))),
          let part = changedPart(before: was, after: picture), part.width > 40, part.height > 20, let menuPicture = picture.cropping(to: part) else {
        throw Trouble(message: "\(what): its menu opened but could not be told from what is behind it")
    }
    examine(menuPicture, "menu")
    let partOnScreen = CGRect(x: whole.minX + part.minX / 2, y: whole.minY + part.minY / 2, width: part.width / 2, height: part.height / 2)
    note("the menu itself: \(Int(partOnScreen.minX)),\(Int(partOnScreen.minY)) \(Int(partOnScreen.width))×\(Int(partOnScreen.height))")
    let rows = try readRows(menuPicture, bounds: partOnScreen)
    guard !rows.isEmpty else { throw Trouble(message: "\(what): its menu opened but no text could be read from it") }
    guard let wanted else { return rows }
    let hits = rows.filter { $0.text.caseInsensitiveCompare(wanted) == .orderedSame }
    guard hits.count == 1, partOnScreen.contains(hits[0].point) else {
        throw Trouble(message: "\(what): \(hits.count) rows read as \"\(wanted)\" (read: \(rows.map(\.text).joined(separator: " | ")))")
    }
    // Move there in small steps, as a hand would, so the menu follows.
    let goal = CGPoint(x: start.x, y: hits[0].point.y)
    for step in 1...12 {
        let part = CGFloat(step) / 12
        mouse(.leftMouseDragged, CGPoint(x: start.x, y: start.y + (goal.y - start.y) * part))
        usleep(15_000)
    }
    usleep(120_000)
    releaseAt = goal
    log("did  RELEASE on row \"\(wanted)\" at \(Int(goal.x)),\(Int(goal.y)) of \(what)")
    return rows
}

/// A pop-up menu that is open already: click the wanted row, or, with none wanted or not found,
/// click the control's own place, where a pop-up shows its ticked row, so it closes unchanged.
func openMenu(_ bounds: CGRect, start: CGPoint, _ what: String, choose wanted: String?) throws -> [SeenRow] {
    usleep(200_000)   // let the menu finish drawing
    func click(_ point: CGPoint) {
        mouse(.mouseMoved, point)
        usleep(150_000)
        mouse(.leftMouseDown, point)
        usleep(60_000)
        mouse(.leftMouseUp, point)
        usleep(150_000)
    }
    let before = CGEvent(source: nil)?.location
    defer { if let before { mouse(.mouseMoved, before) } }
    // The window has a wide clear margin, through which the panel behind can be read.
    let inner = bounds.insetBy(dx: min(60, bounds.width * 0.28), dy: 0)
    let rows = try readRows(capture(bounds), bounds: bounds).filter { inner.contains($0.point) }
    guard let wanted else { click(start); return rows }
    var hits = rows.filter { $0.text.caseInsensitiveCompare(wanted) == .orderedSame }
    if hits.count > 1 {   // the same digit on a fader's scale behind: the menu is in the window's middle
        hits = hits.filter { abs($0.point.x - bounds.midX) < 35 }
    }
    guard hits.count == 1 else {
        click(start)
        throw Trouble(message: "\(what): \(hits.count) rows read as \"\(wanted)\" (read: \(rows.map(\.text).joined(separator: " | ")))")
    }
    click(hits[0].point)
    log("did  CLICK on row \"\(wanted)\" at \(Int(hits[0].point.x)),\(Int(hits[0].point.y)) of \(what)")
    return rows
}

/// The rows of whatever menu Logic has open now.
func openMenuRows(near popup: AXUIElement, deep: Int = 3) -> [AXUIElement] {
    let (_, root) = logic()
    var out: [AXUIElement] = []
    func go(_ element: AXUIElement, _ depth: Int) {
        if (attribute(element, kAXRoleAttribute) as? String) == (kAXMenuItemRole as String) { out.append(element) }
        if depth < deep { children(element).forEach { go($0, depth + 1) } }
    }
    children(popup).forEach { go($0, 0) }
    if out.isEmpty {
        for child in children(root) where (attribute(child, kAXRoleAttribute) as? String) == (kAXMenuRole as String) { go(child, 0) }
    }
    if out.isEmpty, let box = frame(popup) {
        // Ableton Live: an open pop-up's menu is a window of its own with no title, drawn over the
        // pop-up. Of several left open, the one nearest the pop-up counts.
        var best: (CGFloat, [AXUIElement])?
        for window in children(root) where (attribute(window, kAXRoleAttribute) as? String) == (kAXWindowRole as String)
            && (text(attribute(window, kAXTitleAttribute)) ?? "").isEmpty {
            var rows: [AXUIElement] = []; swap(&rows, &out); go(window, 0); swap(&rows, &out)
            guard !rows.isEmpty, let place = frame(window) else { continue }
            let c = CGPoint(x: box.midX, y: box.midY)   // how far the pop-up's middle is from the menu's box
            let far = max(place.minX - c.x, 0, c.x - place.maxX) + max(place.minY - c.y, 0, c.y - place.maxY)
            if far < 40, best == nil || far < best!.0 { best = (far, rows) }
        }
        if let best { out = best.1 }
    }
    if out.isEmpty, let box = frame(popup) {
        // Logic 13's inspector pop-ups: the open menu hangs nowhere in the tree, but Logic
        // reports its rows when asked what is at the pop-up's place.
        var hit: AXUIElement?
        if AXUIElementCopyElementAtPosition(root, Float(box.width > 60 ? box.maxX - 26 : box.midX), Float(box.midY), &hit) == .success, let hit,
           (attribute(hit, kAXRoleAttribute) as? String) == (kAXMenuItemRole as String),
           let menu = attribute(hit, kAXParentAttribute), CFGetTypeID(menu) == AXUIElementGetTypeID() {
            // swiftlint:disable:next force_cast
            go(menu as! AXUIElement, 0)
        }
    }
    if out.isEmpty, let focused = attribute(root, kAXFocusedUIElementAttribute), CFGetTypeID(focused) == AXUIElementGetTypeID() {
        // swiftlint:disable:next force_cast
        var menu = focused as! AXUIElement
        for _ in 0..<3 {
            if (attribute(menu, kAXRoleAttribute) as? String) == (kAXMenuRole as String) { go(menu, 0); break }
            guard let parent = attribute(menu, kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else { break }
            // swiftlint:disable:next force_cast
            menu = parent as! AXUIElement
        }
    }
    return out
}

/// Scrolls a panel (Logic's inspectors) until a control in it can be seen: a pop-up below the visible
/// part takes the press, but its menu opens where nothing can read it. Does nothing when the control
/// is in sight or no scroll bar stands beside it. True when it scrolled.
func bringIntoView(_ element: AXUIElement) -> Bool {
    var here = element
    for _ in 0..<4 {
        guard let up = attribute(here, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { return false }
        // swiftlint:disable:next force_cast
        here = up as! AXUIElement
        for bar in children(here) where (attribute(bar, kAXRoleAttribute) as? String) == (kAXScrollBarRole as String) {
            guard let view = frame(bar), view.height > view.width else { continue }
            // Beside an open Mixer the tracks have hardly more room than one of them: then its middle must show, not all of it.
            func inSight() -> Bool {
                frame(element).map { ($0.minY >= view.minY && $0.maxY <= view.maxY) || ($0.height > view.height / 2 && view.minY + 8 <= $0.midY && $0.midY <= view.maxY - 8) } ?? true
            }
            if inSight() { return false }
            // Its place at the bottom of the scroll and at the top tell where in between it must be.
            func place(_ at: Double) -> Double? {
                let was = frame(element)?.midY
                guard AXUIElementSetAttributeValue(bar, kAXValueAttribute as CFString, at as CFNumber) == .success else { return nil }
                _ = waitFor(0.15) { frame(element)?.midY != was }
                return frame(element).map { Double($0.midY) }
            }
            if let low = place(1), let high = place(0), high - low > 1 {
                _ = place(min(1, max(0, (high - Double(view.midY)) / (high - low))))
                if waitFor(0.3, inSight) { log("did  scroll to a control"); return true }
            }
            for part in [1.0, 0.75, 0.5, 0.25, 0.0] {
                guard AXUIElementSetAttributeValue(bar, kAXValueAttribute as CFString, part as CFNumber) == .success else { return false }
                if waitFor(0.3, inSight) { log("did  scroll to a control  \(part)"); return true }
            }
            return true
        }
    }
    return false
}

/// A row of a list with more than 500 rows, for a find whose place is that list: the list is scrolled from top to bottom, only the
/// rows on screen are read, and it is left where the match shows. All of it is gone through, so that two matches are refused as
/// anywhere else. A list that is sorted by the text looked for ("sorted": true) is halved instead: same texts stand side by side.
/// Nil when the place is no such list.
func seekInLongList(_ find: Find, sorted: Bool) throws -> (Found, rows: Int)? {
    guard var place = find.scopes.first, ["table", "outline"].contains(place.kind?.lowercased() ?? "") else { return nil }
    place.scopes = Array(find.scopes.dropFirst())
    let list = try resolve(place)
    guard let rows = attribute(list.element, kAXRowsAttribute) as? [AXUIElement], rows.count > 500,
          let up = attribute(list.element, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { return nil }
    // swiftlint:disable:next force_cast
    guard let raw = attribute(up as! AXUIElement, kAXVerticalScrollBarAttribute), CFGetTypeID(raw) == AXUIElementGetTypeID() else { return nil }
    // swiftlint:disable:next force_cast
    let bar = raw as! AXUIElement
    var plain = find; plain.scopes = []
    var number: [AXUIElement: Int] = [:]
    for (at, row) in rows.enumerated() { number[row] = at }
    func onScreen() -> [Int] { ((attribute(list.element, kAXVisibleRowsAttribute) as? [AXUIElement]) ?? []).compactMap { number[$0] }.sorted() }
    /// Scrolls until row `top` is the first on screen, or nearly; what is on screen then.
    func show(from top: Int, page: Int) -> [Int] {
        let part = min(1, Double(top) / Double(max(1, rows.count - page)))
        _ = AXUIElementSetAttributeValue(bar, kAXValueAttribute as CFString, part as CFNumber)
        var now: [Int] = []
        for _ in 0..<40 { now = onScreen(); if let first = now.first, let last = now.last, first <= top, last >= min(top, rows.count - 1) { break }; usleep(10_000) }
        return now
    }
    let page = max(1, onScreen().count)
    var top = 0, read: Set<Int> = [], hits: [Int] = []
    if sorted {
        guard let wanted = find.value else { throw Trouble(message: "a sorted list is searched by a text: the find needs \"value\"") }
        func holds(_ at: Int) -> Bool { !search([Node("row", rows[at], 0)], plain).isEmpty }
        /// The row's own text of the kind looked for; nil for a heading.
        func says(_ at: Int) -> String? { var any = plain; any.value = nil; return search([Node("row", rows[at], 0)], any).first?.value }
        var low = 0, high = rows.count - 1
        var look = onScreen()                                      // what shows already comes first: the row may have been looked for just now
        while low <= high, hits.isEmpty {
            let middle = look.isEmpty ? (low + high) / 2 : look[look.count / 2]
            let now = look.isEmpty ? show(from: max(0, middle - page / 2), page: page) : look
            look = []
            let named = now.compactMap { at in says(at).map { (at, $0) } }
            guard let first = named.first, let last = named.last, now.contains(middle) else { throw Trouble(message: "\(place.words) does not scroll as asked: stopped at row \(middle + 1) of \(rows.count)") }
            guard first.1.localizedStandardCompare(last.1) != .orderedDescending else { throw Trouble(message: "\(place.words) is not sorted: \"\(first.1)\" stands before \"\(last.1)\"") }
            hits = now.filter(holds)
            if !hits.isEmpty { hits = show(from: max(0, hits[0] - page / 2), page: page).filter(holds) }
            else if wanted.localizedStandardCompare(first.1) == .orderedAscending { high = first.0 - 1 }
            else if wanted.localizedStandardCompare(last.1) == .orderedDescending { low = last.0 + 1 }
            else { break }
        }
        top = rows.count
    }
    while top < rows.count {
        let now = show(from: max(0, top - page / 6), page: page)      // a little overlap: a scroll bar does not aim to the row
        guard let last = now.last, last >= top, now.contains(top) else { throw Trouble(message: "\(place.words) does not scroll as asked: stopped at row \(top + 1) of \(rows.count)") }
        for at in now where read.insert(at).inserted { if !search([Node("row", rows[at], 0)], plain).isEmpty { hits.append(at) } }
        top = last + 1
    }
    forgetReading()
    guard hits.count == 1 else { throw Trouble(message: "\(plain.words) is in \(hits.count) of the \(rows.count) rows of \(place.words)") }
    _ = show(from: max(0, hits[0] - page / 2), page: page)
    let found = search([Node("\(list.path)/row \(hits[0] + 1)", rows[hits[0]], 0)], plain)
    guard found.count == 1 else { throw Trouble(message: "\(plain.words) matched \(found.count) controls in row \(hits[0] + 1) of \(place.words)") }
    return ((found[0].path, found[0].element), rows.count)
}

/// The menu of a pop-up that is on screen now, or nil. Logic keeps a copy of some pop-ups' menus in
/// the tree for good, with no size: those rows can be read and pressed, but they are not an open menu.
func shownMenu(near popup: AXUIElement) -> AXUIElement? {
    func menu(of row: AXUIElement) -> AXUIElement? {
        guard let up = attribute(row, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { return nil }
        // swiftlint:disable:next force_cast
        return (up as! AXUIElement)
    }
    if let row = openMenuRows(near: popup).first(where: { frame($0).map { $0.width > 0 || $0.height > 0 } ?? true }) { return menu(of: row) }
    guard let box = frame(popup) else { return nil }
    let (_, root) = logic()
    for x in [box.midX, box.maxX - 26] {
        var hit: AXUIElement?
        if AXUIElementCopyElementAtPosition(root, Float(x), Float(box.midY), &hit) == .success, let hit,
           (attribute(hit, kAXRoleAttribute) as? String) == (kAXMenuItemRole as String) { return menu(of: hit) }
    }
    return nil
}

/// Closes the open menu of a pop-up and says whether it is gone. Logic takes a cancel, and the menu
/// then fades for a moment (a press meanwhile would open it anew). Live's menus take no cancel:
/// there a second press on the pop-up closes them.
func closeMenu(near popup: AXUIElement) -> Bool {
    for _ in 0..<3 {
        guard let menu = shownMenu(near: popup) else { return true }
        guard AXUIElementPerformAction(menu, kAXCancelAction as CFString) == .success else { break }
        if waitFor(0.8, { shownMenu(near: popup) == nil }) { return true }
    }
    guard shownMenu(near: popup) != nil else { return true }
    _ = AXUIElementPerformAction(popup, kAXPressAction as CFString)
    return waitFor(1, { shownMenu(near: popup) == nil })
}

// MARK: - Steps

struct Run {
    var project: String?
    var dry = false
}

func value(of element: AXUIElement) -> String { text(attribute(element, kAXValueAttribute)) ?? "" }

func waitFor(_ seconds: Double, _ test: () -> Bool) -> Bool {
    let end = Date().addingTimeInterval(seconds)
    var first = true
    while true {
        // A wait is for something to change, so each further look is a fresh one. The first may
        // use what was just read: nothing has been done since (every act forgets the reading).
        if !first { forgetReading() }
        first = false
        if test() { return true }
        if Date() >= end { return false }
        usleep(100_000)
    }
}

func perform(_ element: AXUIElement, _ action: String, _ what: String) throws {
    guard actions(element).contains(action) else { throw Trouble(message: "\(what) cannot do that (it offers: \(abilities(element).joined(separator: ",")))") }
    let result = AXUIElementPerformAction(element, action as CFString)
    guard result == .success else { throw Trouble(message: "\(what) did not take it (Accessibility error \(result.rawValue))") }
}

/// The Mixer strip a control sits in, and the list of strips around it.
func stripAround(_ element: AXUIElement) -> (strip: AXUIElement, area: AXUIElement)? {
    var current = element
    for _ in 0..<6 {
        guard let up = attribute(current, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { return nil }
        // swiftlint:disable:next force_cast
        let parent = up as! AXUIElement
        if (attribute(parent, kAXRoleAttribute) as? String) == "AXLayoutArea", (attribute(current, kAXRoleAttribute) as? String) == "AXLayoutItem" { return (current, parent) }
        current = parent
    }
    return nil
}

/// The numbers of the tracks that are selected now, read from the track headers ("Track 3 “Oboe”").
func selectedTrackNumbers() -> [Int] {
    var place = Find(); place.kind = "Group"; place.name = "Tracks header"
    let places = searchNearest(windowsRead(), place)
    guard places.count == 1 else { return [] }
    var item = Find(); item.kind = "LayoutItem"; item.selected = true
    return search(places, item).compactMap { node in
        let parts = (node.name ?? "").split(separator: " ")
        return parts.count >= 2 && parts[0] == "Track" ? Int(parts[1]) : nil
    }
}

/// Whether a control in a Mixer strip is scrolled out of sight sideways. The left 100 points of
/// the Mixer hold its row labels, which cover a strip there: "maybe" says the strip is in that part.
func outOfSight(_ element: AXUIElement) -> (out: Bool, maybe: Bool) {
    guard let (_, area) = stripAround(element), let around = frame(area), let own = frame(element) else { return (false, false) }
    if own.midX < around.minX || own.midX > around.maxX { return (true, false) }
    return (false, own.minX < around.minX + 100)
}

/// A press for a control that may sit in a Mixer strip scrolled out of sight (Logic ignores a
/// press there). Selecting the strip makes Logic scroll the Mixer to it, so the strip is selected
/// for the moment of the press, and the tracks selected before are selected again afterwards.
/// For that moment live MIDI goes to that one track only.
func pressReaching(_ element: AXUIElement, _ what: String, force: Bool = false) throws {
    guard let (strip, area) = stripAround(element), let around = frame(area), force || outOfSight(element).out else {
        return try perform(element, kAXPressAction as String, what)
    }
    let strips = children(area).filter { (attribute($0, kAXRoleAttribute) as? String) == "AXLayoutItem" }
    let before = selectedTrackNumbers().filter { $0 >= 1 && $0 <= strips.count }.map { strips[$0 - 1] }
    guard AXUIElementSetAttributeValue(area, kAXSelectedChildrenAttribute as CFString, [strip] as CFArray) == .success else {
        throw Trouble(message: "\(what) is in a Mixer strip scrolled out of sight, and the strip could not be selected to bring it into view")
    }
    log("did  select for a moment, to scroll the Mixer to  \(what)")
    defer {
        if !before.isEmpty {
            usleep(150_000)
            _ = AXUIElementSetAttributeValue(area, kAXSelectedChildrenAttribute as CFString, before as CFArray)
            log("did  select again the \(before.count) track(s) selected before")
            forgetReading()
        }
    }
    let inView = waitFor(2) { frame(element).map { $0.minX >= around.minX + 90 && $0.maxX <= around.maxX } ?? false }
    guard inView else { throw Trouble(message: "\(what) is in a Mixer strip scrolled out of sight, and selecting the strip did not bring it into view") }
    usleep(200_000)
    try perform(element, kAXPressAction as String, what)
}

func menuRow(_ trail: String, evenGreyed: Bool = false) throws -> AXUIElement {
    let (_, root) = logic()
    guard let rawBar = attribute(root, kAXMenuBarAttribute), CFGetTypeID(rawBar) == AXUIElementGetTypeID() else { throw Trouble(message: "\(appName)'s menu bar did not read") }
    // swiftlint:disable:next force_cast
    var current = rawBar as! AXUIElement
    if trail.hasPrefix("key:") {
        // By its shortcut ("key:⇧⌘R"), which stays the same when the app's language changes. The row is pressed like any other: no key is sent.
        let wanted = String(trail.dropFirst(4)).uppercased()
        var hits: [AXUIElement] = []
        func walk(_ holder: AXUIElement, _ depth: Int) {
            for menu in children(holder) { for item in children(menu) {
                if let key = text(attribute(item, "AXMenuItemCmdChar")), menuKey(item, key).uppercased() == wanted { hits.append(item) }
                if depth < 3 && !children(item).isEmpty { walk(item, depth + 1) }
            } }
        }
        for top in children(current) { walk(top, 0) }
        guard hits.count == 1 else { throw Trouble(message: "the shortcut \(wanted) is on \(hits.count) menu rows") }
        guard evenGreyed || ((attribute(hits[0], kAXEnabledAttribute) as? Bool) ?? true) else { throw Trouble(message: "menu row \"\(trail)\" is greyed") }
        return hits[0]
    }
    let parts = trail.components(separatedBy: " > ")
    for (depth, part) in parts.enumerated() {
        let rows = depth == 0 ? children(current) : children(current).flatMap(children)
        // "Delete Track|Delete # Tracks": either name, # being any whole number. Such a row counts what is selected, and says so only once its menu was opened.
        func called(_ row: AXUIElement, _ name: String) -> Bool {
            let title = text(attribute(row, kAXTitleAttribute)) ?? ""
            return title.caseInsensitiveCompare(name) == .orderedSame || name.split(separator: "|").contains { one in
                let shape = title.split(separator: " ").map { $0.allSatisfy(\.isNumber) ? "#" : String($0) }.joined(separator: " ")
                return title.caseInsensitiveCompare(one) == .orderedSame || (one.contains("#") && shape.caseInsensitiveCompare(one) == .orderedSame)
            }
        }
        var hits = rows.filter { called($0, part) }
        // "Cycle Off: Merge": the row Merge under the greyed heading Cycle Off, up to the next heading or line. For menus that hold a name twice.
        if hits.isEmpty, let colon = part.range(of: ": "), rows.filter({ called($0, String(part[..<colon.lowerBound])) }).count == 1,
           let heading = rows.firstIndex(where: { called($0, String(part[..<colon.lowerBound])) }), (attribute(rows[heading], kAXEnabledAttribute) as? Bool) == false {
            hits = rows[(heading + 1)...].prefix { !(text(attribute($0, kAXTitleAttribute)) ?? "").isEmpty && (attribute($0, kAXEnabledAttribute) as? Bool) ?? true }
                .filter { called($0, String(part[colon.upperBound...])) }
        }
        guard hits.count == 1 else { throw Trouble(message: "menu row \"\(part)\" of \"\(trail)\" matched \(hits.count) rows") }
        current = hits[0]
    }
    guard evenGreyed || ((attribute(current, kAXEnabledAttribute) as? Bool) ?? true) else { throw Trouble(message: "menu row \"\(trail)\" is greyed") }
    return current
}

/// "if_it_fails": {"from": 4, "to": 13, "steps": [...]}: when a step from 4 to 13 fails, the panel the recipe had
/// opened by then is closed again, since a panel left open blocks everything after it. Only between those steps: before
/// them an open panel is somebody else's, after them the work is under way. Only "press" and "close", in a dialog or in a window the step names.
func namesItsWindow(_ step: [String: Any]) -> Bool {
    (step["any_window"] as? Bool) == true && (((step["find"] as? [String: Any])?["in"] as? [[String: Any]]) ?? []).contains { ($0["kind"] as? String) == "Window" && $0["name"] != nil }
}
func tidyUp(_ recipe: [String: Any], failedAt: Int, _ arguments: [String: String], _ run: Run) {
    guard let plan = recipe["if_it_fails"] as? [String: Any], let from = plan["from"] as? Int, let to = plan["to"] as? Int,
          let steps = plan["steps"] as? [[String: Any]], failedAt >= from, failedAt <= to else { return }
    inRecipe = false
    for raw in steps {
        guard let step = (try? fill(raw, arguments)) as? [String: Any] else { continue }
        guard ["press", "close"].contains(step["do"] as? String ?? ""), (step["in_dialog"] as? Bool) == true || (step["any_window"] as? Bool) != true || namesItsWindow(step) else { continue }
        forgetReading()
        do {
            say("        tidied up: " + (try runStep(step, run)))
            Thread.sleep(forTimeInterval: 0.5)
        } catch let trouble as Trouble { say("        could not tidy up: \(trouble.message)") } catch {}
    }
    forgetReading()
}

/// After a value the control does not take (a fader at 99 dB stops at its loudest): the value it had goes back.
func putBack(_ element: AXUIElement, _ before: NSNumber?) -> String {
    guard let before else { return "" }
    // A control can lag behind what it was set to: it has to stand at the value for a moment.
    var last = Double.nan, still = 0
    for _ in 0..<1000 {
        var now = (attribute(element, kAXValueAttribute) as? NSNumber)?.doubleValue ?? .nan
        if now == before.doubleValue { usleep(60_000); now = (attribute(element, kAXValueAttribute) as? NSNumber)?.doubleValue ?? .nan; if now == before.doubleValue { break } }
        guard AXUIElementSetAttributeValue(element, kAXValueAttribute as CFString, before) == .success else { break }
        usleep(5_000)
        if now == last { still += 1; usleep(40_000); if still > 5 { break } } else { still = 0 }
        last = now
    }
    let now = (attribute(element, kAXValueAttribute) as? NSNumber)?.doubleValue
    log("did  put back \(before)")
    return now == before.doubleValue ? ". Put back to \(before)" : ". It was \(before) before and could not be put back"
}

/// One step. Returns the line to print. Throws when the step cannot be done as written.
func runStep(_ step: [String: Any], _ run: Run) throws -> String {
    if !run.dry { answerKnownAlerts() }
    do { return try runStepOnce(step, run) } catch let trouble as Trouble {
        // Any trouble may be the alert's doing: if one is open now, answer it and try the step once more.
        guard !run.dry, answerKnownAlerts() else { throw trouble }
        forgetReading()
        return try runStepOnce(step, run)
    }
}

var inRecipe = false     // a step of a recipe, not a single command: those answer at once
/// Where track N's strip stands in Logic's Mixer. Tracks in a folded stack and hidden tracks have no strip there but keep their
/// numbers, so the strips are counted as the track headers are: the strip of the third header is the third one. Without such a header
/// the number itself is the place; the step after a select checks which track it was.
func stripPlace(_ number: Int) -> Int {
    var headers = Find(); headers.kind = "Group"; headers.name = "Tracks header"
    guard let area = try? resolve(headers) else { return number }
    let shown = children(area.element).filter { (attribute($0, kAXRoleAttribute) as? String) == "AXLayoutItem" }
    return shown.firstIndex { (text(attribute($0, kAXDescriptionAttribute)) ?? "").hasPrefix("Track \(number) “") }.map { $0 + 1 } ?? number
}
func runStepOnce(_ given: [String: Any], _ run: Run) throws -> String {
    var step = given
    guard var verb = step["do"] as? String else { throw Trouble(message: "a step needs \"do\"") }
    // "in_menu": a check on a row of a button's own menu ({"do": "expect", "find": the button, "in_menu": "Pre Fader",
    // "is": "ticked"}). The menu is opened for it and closed again, so it runs under the rules for acting.
    if ["expect", "wait"].contains(verb), let row = step["in_menu"] as? String {
        guard let want = step["is"] as? String, ["enabled", "greyed", "ticked", "unticked"].contains(want) else { throw Trouble(message: "a menu row check needs \"is\": \"enabled\", \"greyed\", \"ticked\" or \"unticked\"") }
        verb = "choose-path"; step["do"] = verb; step["to"] = row; step["only_look"] = want
    }
    currentVerb = verb; currentTarget = ((step["find"] as? [String: Any])?["name"] as? String) ?? (step["row"] as? String) ?? ""
    projectText = run.project
    let acting = ["press", "ensure", "set", "pick", "select", "choose", "choose-path", "rows", "menu", "raise", "close", "fill", "click", "unfold", "fold", "showmenu", "open", "download-pack", "type", "key"].contains(verb)
    let wasDialogOnly = dialogOnly, wasAnyWindow = anyWindow
    dialogOnly = (step["in_dialog"] as? Bool) ?? false
    anyWindow = (step["any_window"] as? Bool) ?? false
    noProject = (step["no_project"] as? Bool) ?? false
    projectText = run.project
    if dialogOnly != wasDialogOnly || anyWindow != wasAnyWindow { forgetReading() }
    // "unless" is looked for where the step itself looks (in the dialog, for an in_dialog step).
    // "unless_wait": seconds to give the thing a chance to show (a file list still filling).
    if let rawUnless = step["unless"] as? [String: Any], waitFor(run.dry ? 0 : ((step["unless_wait"] as? NSNumber)?.doubleValue ?? 0), { (try? resolve(try Find(rawUnless))) != nil }) {
        return "skipped (\(try Find(rawUnless).words) is there): \(verb)"
    }
    // "only_if": the step is done only when this thing shows within "only_if_wait" seconds (a question
    // that comes up only sometimes, like Save on closing a changed project).
    if let rawIf = step["only_if"] as? [String: Any], !waitFor(run.dry ? 0 : ((step["only_if_wait"] as? NSNumber)?.doubleValue ?? 0), { forgetReading(); return (try? resolve(try Find(rawIf))) != nil }) {
        return "skipped (\(try Find(rawIf).words) did not show): \(verb)"
    }
    if dialogOnly && verb == "menu" { throw Trouble(message: "a menu row is not inside a dialog") }
    if acting && !run.dry, let why = refusal(project: run.project, inDialog: dialogOnly) {
        log("REFUSED  \(verb)  \(why)")
        throw Trouble(message: "refused: \(why)")
    }
    if verb == "menu", !run.dry, let why = wrongMainWindow(run.project) {
        log("REFUSED  \(verb)  \(why)")
        throw Trouble(message: "refused: \(why)")
    }
    if verb == "expect" || verb == "wait", let within = (step["saved_within"] as? NSNumber)?.doubleValue {
        // Proof of a save: the project's own data file (the window's document, a .logicx package)
        // was written in the last so-many seconds. Logic shows no "unsaved" flag to read.
        let windows = windowsRead()
        guard windows.count == 1, let raw = attribute(windows[0].element, kAXDocumentAttribute) as? String, let url = URL(string: raw) else {
            throw Trouble(message: "the project's file could not be read from its window")
        }
        func newest() -> Date? {
            let alternatives = url.appendingPathComponent("Alternatives")
            let folders = (try? FileManager.default.contentsOfDirectory(at: alternatives, includingPropertiesForKeys: nil)) ?? []
            return folders.compactMap { (try? FileManager.default.attributesOfItem(atPath: $0.appendingPathComponent("ProjectData").path))?[.modificationDate] as? Date }.max()
        }
        let ok = waitFor(run.dry ? 0 : ((step["timeout"] as? NSNumber)?.doubleValue ?? 10)) { newest().map { Date().timeIntervalSince($0) <= within } ?? false }
        guard ok else { throw Trouble(message: "the check failed: \(url.lastPathComponent) was last written \(newest().map { "\(Int(Date().timeIntervalSince($0))) s ago" } ?? "never"), not within \(Int(within)) s") }
        return "check passed: \(url.lastPathComponent) was written within the last \(Int(within)) s"
    }
    if verb == "expect" || verb == "wait", let trail = step["row"] as? String {
        // The state of a menu row: "is": "ticked" or "unticked", "enabled" or "greyed" (File > Save is greyed when there is
        // nothing to save). Logic greys rows wholesale while it is in the background, so this is
        // only true with Logic in front, and is refused otherwise.
        guard let want = step["is"] as? String, ["enabled", "greyed", "ticked", "unticked"].contains(want) else { throw Trouble(message: "a menu row check needs \"is\": \"enabled\", \"greyed\", \"ticked\" or \"unticked\"") }
        guard logic().app.isActive else { throw Trouble(message: "menu row \"\(trail)\" can only be judged with \(appName) in front") }
        var state = "not found"
        let ok = waitFor(run.dry ? 0 : ((step["timeout"] as? NSNumber)?.doubleValue ?? 3)) {
            if want.hasSuffix("ticked") {
                do {
                    let row = try menuRow(trail, evenGreyed: true)
                    state = (text(attribute(row, "AXMenuItemMarkChar")) ?? "").isEmpty ? "unticked" : "ticked"
                } catch let trouble as Trouble { state = trouble.message } catch {}
                return state == want
            }
            do { _ = try menuRow(trail); state = "enabled" } catch let trouble as Trouble { state = trouble.message.hasSuffix("is greyed") ? "greyed" : trouble.message } catch {}
            return state == want
        }
        guard ok else { throw Trouble(message: "the check failed: menu row \(trail) is \(state), not \(want)") }
        return "check passed: menu row \(trail) is \(want)"
    }
    if verb == "menu" {
        guard let trail = step["row"] as? String else { throw Trouble(message: "menu needs \"row\"") }
        // A row can be greyed for a moment after a window is raised or Logic comes forward: wait for it.
        var row: AXUIElement?, last = Trouble(message: "menu row \"\(trail)\" was not found")
        _ = waitFor(run.dry ? 0 : ((step["timeout"] as? NSNumber)?.doubleValue ?? 3)) {
            // "even_greyed": a row in a submenu can read greyed only because the submenu was never
            // opened (its state is refreshed on opening). The press is then tried anyway, and the
            // next step must check what was meant to follow.
            do { row = try menuRow(trail, evenGreyed: (step["even_greyed"] as? Bool) ?? false); return true } catch let trouble as Trouble { last = trouble; return false } catch { return false }
        }
        // A submenu never opened since the app started can also have no rows at all (Project Alternatives).
        // And a row that counts keeps its old name: after work with two tracks it says "Rename 2 Tracks" until the menu is opened again.
        let neverOpened = trail.contains(" > ") && last.message.hasSuffix("matched 0 rows")
        if row == nil, last.message.hasSuffix("is greyed") || neverOpened, !run.dry, logic().app.isActive {
            // Logic refreshes a menu's rows only when the menu is opened, so a row can read greyed
            // though it is not. Open its top menu (a press that only answers once the menu closes,
            // so it is sent from the side), let the submenus above the row open too, and look again.
            let (_, root) = logic()
            let parts = trail.components(separatedBy: " > ")
            if let rawBar = attribute(root, kAXMenuBarAttribute), CFGetTypeID(rawBar) == AXUIElementGetTypeID(),
               // swiftlint:disable:next force_cast
               let top = children(rawBar as! AXUIElement).first(where: { (text(attribute($0, kAXTitleAttribute)) ?? "") == parts[0] }) {
                DispatchQueue.global().async { _ = AXUIElementPerformAction(top, kAXPressAction as CFString) }
                usleep(600_000)
                for depth in 1..<max(parts.count - 1, 1) where parts.count > 2 {
                    if let between = try? menuRow(parts[0...depth].joined(separator: " > "), evenGreyed: true) {
                        DispatchQueue.global().async { _ = AXUIElementPerformAction(between, kAXPressAction as CFString) }
                        usleep(500_000)
                    }
                }
                log("did  open menu \(parts[0]) to refresh its rows")
                if let fresh = try? menuRow(trail) {
                    row = fresh
                } else {
                    for menu in children(top) { _ = AXUIElementPerformAction(menu, kAXCancelAction as CFString) }
                }
            }
        }
        guard let row else {
            // A question in a window of its own that is no dialog ("Save as new Alternative") greys the menus and is easily missed.
            let asking = windowsOfLogic().map(\.element).filter { (attribute($0, kAXModalAttribute) as? Bool) == true }.compactMap { text(attribute($0, kAXTitleAttribute)) }
            if last.message.hasSuffix("is greyed"), !asking.isEmpty { throw Trouble(message: last.message + ". Open and waiting for an answer: \(asking.joined(separator: ", "))") }
            throw last
        }
        if run.dry { return "would press menu row \(trail)" }
        try perform(row, kAXPressAction as String, "menu row \(trail)")
        log("did  menu  \(trail)")
        return "pressed menu row \(trail)"
    }
    if verb == "fill" {
        // Writes into the text field Logic itself has put the cursor in (after "Rename Track", in
        // a save sheet…) and confirms it. No keys are sent. "was" names the text that must be in
        // the field now: with another text there, the field is confirmed unchanged and the step fails.
        guard let to = step["to"] as? String else { throw Trouble(message: "fill needs \"to\"") }
        let (_, root) = logic()
        var field: AXUIElement?
        _ = waitFor(run.dry ? 0 : 2) {
            guard let raw = attribute(root, kAXFocusedUIElementAttribute), CFGetTypeID(raw) == AXUIElementGetTypeID() else { return false }
            // swiftlint:disable:next force_cast
            let element = raw as! AXUIElement
            guard [kAXTextFieldRole as String, kAXTextAreaRole as String].contains((attribute(element, kAXRoleAttribute) as? String) ?? "") else { return false }
            field = element
            return true
        }
        guard let field else { throw Trouble(message: "\(appName) has no text field open for typing") }
        var settable: DarwinBoolean = false
        guard AXUIElementIsAttributeSettable(field, kAXValueAttribute as CFString, &settable) == .success, settable.boolValue else {
            throw Trouble(message: "the text field \(appName) has open cannot be written to")
        }
        let now = value(of: field)
        if run.dry { return "would write \"\(to)\" into the open text field (now \"\(now)\")" }
        if let was = step["was"] as? String, now != was {
            _ = AXUIElementPerformAction(field, kAXConfirmAction as CFString)
            throw Trouble(message: "the open text field holds \"\(now)\", not \"\(was)\"; left as it was")
        }
        guard AXUIElementSetAttributeValue(field, kAXValueAttribute as CFString, to as NSString) == .success else {
            throw Trouble(message: "the open text field did not take the text")
        }
        if (step["confirm"] as? Bool) ?? true { try perform(field, kAXConfirmAction as String, "the open text field") }
        log("did  fill  \"\(now)\" -> \"\(to)\"")
        return "wrote \"\(to)\" into the open text field (was \"\(now)\")"
    }
    guard let rawFind = step["find"] as? [String: Any] else { throw Trouble(message: "\(verb) needs \"find\"") }
    let find = try Find(rawFind)
    let timeout = (step["timeout"] as? NSNumber)?.doubleValue ?? 4
    if acting && inRecipe && !run.dry {
        // An app draws its panes anew when one opens, closes or changes size, and for a moment their controls
        // are not there. Only looked at again, before anything is done; any other answer than "0" is not waited on.
        _ = waitFor(1.5) {
            do { _ = try resolve(find); return true } catch let trouble as Trouble { return !trouble.message.contains("matched 0 controls") } catch { return true }
        }
    }
    switch verb {
    case "read":
        let found = try resolve(find)
        let (kind, name, value) = describe(found.element)     // a read gives the whole value, on one line: a dialog's question is longer than 40 characters
        return "\(found.path)  \(kind)" + (name.map { " \"\($0)\"" } ?? "") + (value.map { " =" + $0.replacingOccurrences(of: "\n", with: " ") } ?? "")
    case "attrs":
        let found = try resolve(find)
        var names: CFArray?
        AXUIElementCopyAttributeNames(found.element, &names)
        for name in (names as? [String]) ?? [] {
            var settable: DarwinBoolean = false
            AXUIElementIsAttributeSettable(found.element, name as CFString, &settable)
            let raw = attribute(found.element, name)
            let shown = text(raw) ?? (raw.map { String(describing: $0).prefix(70).replacingOccurrences(of: "\n", with: " ") } ?? "-")
            print("    \(name)\(settable.boolValue ? " [settable]" : "") = \(shown)")
        }
        print("    actions: \(actions(found.element).joined(separator: ", "))")
        return oneLine(found)
    case "look":
        let found = try resolve(find)
        var options = Options()
        options.depth = (step["depth"] as? NSNumber)?.intValue ?? 8
        options.max = 150
        walk(found.element, found.path, 0, options)
        return "looked at \(find.words)"
    case "wait", "expect":
        let gone = (step["gone"] as? Bool) ?? false
        if run.dry && verb == "wait" { return "would wait up to \(timeout) s for \(find.words)" + (gone ? " to go" : "") }
        var last = ""
        let ok = waitFor(run.dry ? 0 : timeout) {
            do { _ = try resolve(find); return !gone } catch let trouble as Trouble { last = trouble.message; return gone && (last.contains("matched 0") || last.hasPrefix("no window of \(appName)'s")) } catch { return false }
        }
        guard ok else { throw Trouble(message: (verb == "expect" ? "the check failed: " : "waited \(timeout) s: ") + (last.isEmpty ? "\(find.words) is still there" : last)) }
        return (verb == "expect" ? "check passed: " : "there: ") + find.words + (gone ? " is gone" : "")
    case "press":
        let found = try resolve(find)
        if run.dry { return "would press \(oneLine(found))" }
        // "error_ok": Logic can report a press as failed when the press itself brings up a sheet
        // (Bounce over a file that exists). The step after it must check what was meant to follow.
        do { try pressReaching(found.element, find.words) } catch let trouble as Trouble {
            guard (step["error_ok"] as? Bool) == true, trouble.message.contains("Accessibility error") else { throw trouble }
            log("did  press (reported as failed: \(trouble.message))  \(oneLine(found))")
            return "pressed \(oneLine(found)) (\(appName) reported an error; going on)"
        }
        log("did  press  \(oneLine(found))")
        return "pressed \(oneLine(found))"
    case "raise":
        // Makes a window Logic's main one (menus act on the main window). Logic itself is not
        // brought forward. When Logic has just come forward it may put another window back on
        // top a moment later, so the window is raised until it has stayed main for half a second.
        let found = try resolve(find)
        func isMain() -> Bool { (attribute(found.element, kAXMainAttribute) as? Bool) == true }
        if run.dry { return isMain() ? "already the main window: \(oneLine(found))" : "would make \(oneLine(found)) \(appName)'s main window" }
        var raised = false
        let end = Date().addingTimeInterval(max(timeout, 4))
        var stableSince: Date?
        while Date() < end {
            if isMain() {
                if stableSince == nil { stableSince = Date() }
                if Date().timeIntervalSince(stableSince!) >= 0.5 { break }
            } else {
                stableSince = nil
                try perform(found.element, kAXRaiseAction as String, find.words)
                _ = AXUIElementSetAttributeValue(found.element, kAXMainAttribute as CFString, kCFBooleanTrue)
                raised = true
            }
            usleep(100_000)
        }
        guard isMain() else { throw Trouble(message: "\(find.words) was raised but did not stay \(appName)'s main window") }
        if raised { log("did  raise  \(oneLine(found))") }
        return raised ? "made \(find.words) \(appName)'s main window" : "already the main window: \(oneLine(found))"
    case "click":
        // For the few controls that ignore an Accessibility press (a track header's buttons): one
        // real click, sent only with Logic in front, on top at the point, and reporting this control there.
        let found = try resolve(find)
        if let wanted = step["is"] as? String, value(of: found.element).caseInsensitiveCompare(wanted) == .orderedSame { return "already \(wanted): \(oneLine(found))" }
        if run.dry { return "would click \(oneLine(found))" }
        try aimedClick(found.element, find.words)
        if let wanted = step["is"] as? String {
            guard waitFor(timeout, { sameValue((try? resolve(find)).map { value(of: $0.element) } ?? "", wanted) }) else {
                throw Trouble(message: "\(find.words) was clicked but did not become \(wanted)")
            }
            return "clicked, now \(wanted): \(find.words)"
        }
        return "clicked \(oneLine(found))"
    case "type", "key":
        // Keystrokes (the user's ruling of 2026-12-23): only from a recipe, only to the app's own process, only with
        // the app in front and the named field or control where the keys will land, never into a password field, never
        // a line break or Return that would send a message or press a dialog's button. Each one is logged.
        return try sendKeys(verb, step, find, run)
    case "download-pack":
        // The ONE keystroke this tool sends (the user's ruling of 2026-12-22): Ableton Live starts a
        // pack download only on the Enter key. Sent only to Live's own process, only for a browser
        // row whose name says "press Enter to start downloading", and only once that very row
        // has the keyboard focus.
        let found = try resolve(find)
        let name = describe(found.element).name ?? ""
        guard targetBundleID == "com.ableton.live" else { throw Trouble(message: "download-pack is for Ableton Live only") }
        guard (attribute(found.element, kAXRoleAttribute) as? String) == (kAXRowRole as String), (name.hasSuffix("press Enter to start downloading") || name.hasSuffix("press Enter to continue downloading") || name.hasSuffix("press Enter to install")) else {   // continue: a download paused by quitting Live
            throw Trouble(message: "\(find.words) is not a pack row that offers a download")
        }
        if run.dry { return "would focus \(oneLine(found)) and send Enter to Live" }
        // A hidden Live has no window that takes a key: Enter is lost, though the row says it has the focus (seen on Live 12.4.17,
        // 2026-12-27). So a hidden Live is shown, behind whatever is in front, and hidden again once the row has changed.
        let live = logic().app, wasHidden = live.isHidden
        if wasHidden {
            live.unhide()
            guard waitFor(3, { RunLoop.current.run(until: Date().addingTimeInterval(0.02)); return !live.isHidden }) else { throw Trouble(message: "Live is hidden and could not be shown; no key was sent") }
            usleep(300_000)
        }
        // Hidden again, unless the user has gone to it meanwhile. Not after an install: a Live hidden while it installs leaves its
        // "Preparing installation" window standing for good (seen 2026-12-27).
        defer { if wasHidden && !live.isActive && !name.hasSuffix("press Enter to install") { live.hide() } }
        // Live marks the row the keys go to as focused, and lets the focus be set directly.
        if (attribute(found.element, kAXFocusedAttribute) as? Bool) != true {
            if AXUIElementSetAttributeValue(found.element, kAXFocusedAttribute as CFString, kCFBooleanTrue) != .success { try aimedClick(found.element, find.words) }
            usleep(300_000)
        }
        guard (attribute(found.element, kAXFocusedAttribute) as? Bool) == true else { throw Trouble(message: "\(find.words) could not be made the focused row; no key was sent") }
        let pid = live.processIdentifier
        let source = CGEventSource(stateID: .hidSystemState)
        for down in [true, false] {
            guard let key = CGEvent(keyboardEventSource: source, virtualKey: 36, keyDown: down) else { throw Trouble(message: "the Enter key could not be made") }
            key.postToPid(pid)
            usleep(60_000)
        }
        log("did  download-pack (Enter sent to Live only)  \(name)")
        _ = waitFor(2) { (describe(found.element).name ?? "") != name }
        return "asked Live to download: \(name.components(separatedBy: ", press Enter")[0])"
    case "close":
        // Closes a window by its own close button (for a dialog window: with in_dialog).
        let found = try resolve(find)
        guard let raw = attribute(found.element, kAXCloseButtonAttribute), CFGetTypeID(raw) == AXUIElementGetTypeID() else {
            throw Trouble(message: "\(find.words) has no close button")
        }
        if run.dry { return "would close \(oneLine(found))" }
        // swiftlint:disable:next force_cast
        // Logic can report the press as failed and close the window all the same (seen with a plug-in's window):
        // what counts is whether the window is gone.
        do { try perform(raw as! AXUIElement, kAXPressAction as String, "the close button of \(find.words)") } catch {
            guard waitFor(1.5, { !windowsOfLogic().contains { CFEqual($0.element, found.element) } }) else { throw error }
        }
        log("did  close  \(oneLine(found))")
        // "may_ask": true is for a window whose app may first ask about unsaved changes: the step is then done
        // when the window is gone or still there, and the recipe's next step answers the question.
        let mayAsk = (step["may_ask"] as? Bool) ?? false
        guard waitFor(mayAsk ? min(timeout, 1.5) : timeout, { !windowsOfLogic().contains { CFEqual($0.element, found.element) } }) else {
            if mayAsk { return "asked \(find.words) to close; it is still there (a question may be up)" }
            throw Trouble(message: "\(find.words) was asked to close and is still there")
        }
        return "closed \(find.words)"
    case "ensure":
        guard let wanted = step["is"] as? String else { throw Trouble(message: "ensure needs \"is\"") }
        let found = try resolve(find)
        let now = value(of: found.element)
        if sameValue(now, wanted) { return "already \(wanted): \(oneLine(found))" }
        // A wanted state the control can never show must not press it: the press would flip it.
        if switchState(now) != nil && switchState(wanted) == nil && wanted != "2" { throw Trouble(message: "\(find.words) shows \(now) and can never show \"\(wanted)\": nothing was pressed") }
        if run.dry { return "would press \(oneLine(found)) to make it \(wanted)" }
        let hidden = outOfSight(found.element)
        // -25204: the press arrived and the app was too busy with it to answer (Logic's Library opening). What the control shows then decides.
        var unanswered = false
        do { try pressReaching(found.element, find.words) } catch let trouble as Trouble {
            // "error_ok": Logic reports the press of a box in its Browser as failed and ticks it all the same.
            guard trouble.message.contains("-25204") || ((step["error_ok"] as? Bool) == true && trouble.message.contains("Accessibility error")) else { throw trouble }
            unanswered = trouble.message.contains("-25204")
        }
        log("did  press (ensure \(wanted))\(unanswered ? ", not answered" : "")  \(oneLine(found))")
        // The control may be rebuilt by the press, so it is found again while waiting.
        func became() -> Bool { waitFor(unanswered ? max(timeout, 15) : timeout, { sameValue((try? resolve(find)).map { value(of: $0.element) } ?? "", wanted) }) }
        if !became() {
            // A strip at the Mixer's left edge can be under the row labels: once more, scrolled to.
            guard !unanswered, hidden.maybe, !hidden.out, let again = try? resolve(find) else { throw Trouble(message: "\(find.words) was pressed but did not become \(wanted)") }
            try pressReaching(again.element, find.words, force: true)
            log("did  press again after scrolling to it (ensure \(wanted))  \(oneLine(again))")
            guard became() else { throw Trouble(message: "\(find.words) was pressed but did not become \(wanted)") }
        }
        return "pressed, now \(wanted): \(find.words)"
    case "set":
        guard let to = step["to"] else { throw Trouble(message: "set needs \"to\"") }
        var found = try resolve(find)
        var settable: DarwinBoolean = false
        if inRecipe && !run.dry {        // just drawn anew, a field can be there and not take a value yet
            _ = waitFor(1.5) {
                if let again = try? resolve(find) { found = again }
                return (AXUIElementIsAttributeSettable(found.element, kAXValueAttribute as CFString, &settable) == .success && settable.boolValue) || actions(found.element).contains(kAXIncrementAction as String)
            }
        }
        guard AXUIElementIsAttributeSettable(found.element, kAXValueAttribute as CFString, &settable) == .success, settable.boolValue else {
            // A number box that takes no value but steps up and down (Ableton Live's bar, beat and
            // tempo boxes): step it to the number, reading it back each time.
            var names: CFArray?
            let steps = AXUIElementCopyActionNames(found.element, &names) == .success ? (names as? [String] ?? []) : []
            // "12 semitones" is 12; "1 1 1" and "Off" are no numbers.
            func number(_ text: String) -> Double? {
                let words = text.split(separator: " ", maxSplits: 1).map(String.init)
                return Double(text) ?? (words.count == 2 && words[1].first.map { $0.isLetter || $0 == "%" } == true ? Double(words[0]) : nil)
            }
            guard let goal = Double("\(step["to"]!)"), steps.contains(kAXIncrementAction as String), steps.contains(kAXDecrementAction as String),
                  var now = number(value(of: found.element)) else { throw Trouble(message: "\(find.words) cannot be set") }
            if run.dry { return "would step \(oneLine(found)) to \(to)" }
            var count = 0, stuck = 0, steady = 0, size = 0.0, bursts = true
            while now != goal && count < 20000 && stuck < 3 {
                // Far away and moving evenly: many steps at once, then one look at where that led. A look after every step costs 30 ms in Logic.
                let left = size > 0 ? Int((abs(goal - now) / size).rounded(.down)) : 0
                if bursts && steady >= 4 && left > 8 {
                    let many = min(left - 3, 50), aim = now + (now < goal ? 1 : -1) * Double(many) * size, action = now < goal ? kAXIncrementAction : kAXDecrementAction
                    for _ in 0..<many { _ = AXUIElementPerformAction(found.element, action as CFString) }
                    var seen = number(value(of: found.element)) ?? now, still = 0
                    while abs(seen - aim) > size / 2 && still < 60 {
                        usleep(5_000); let again = number(value(of: found.element)) ?? seen
                        if again == seen { still += 1 } else { still = 0; seen = again }
                    }
                    if abs(seen - aim) > size / 2 { bursts = false }      // it does not count them all, or met its end: back to single steps
                    now = seen; count += many; continue
                }
                _ = AXUIElementPerformAction(found.element, (now < goal ? kAXIncrementAction : kAXDecrementAction) as CFString)
                // Logic's inspector shows the new number a moment later: stepping again before that goes one too far.
                var next = number(value(of: found.element)) ?? now, waited = 0
                while next == now && waited < 60 { usleep(5_000); waited += 1; next = number(value(of: found.element)) ?? now }
                if next == now { stuck += 1 } else { stuck = 0 }
                let moved = abs(next - now); if moved > 0 && abs(moved - size) < moved / 1000 { steady += 1 } else { steady = 0; size = moved }
                if (now < goal) != (next < goal) && next != goal { now = next; break }   // stepped over it: the box counts in bigger steps
                now = next; count += 1
            }
            log("did  step to \(to) in \(count) steps, reads \(value(of: found.element))  \(oneLine(found))")
            guard now == goal else { throw Trouble(message: "\(find.words) was stepped towards \(to) and stopped at \(value(of: found.element))") }
            return "stepped \(find.words) to \(to) in \(count) steps"
        }
        let confirm = (step["confirm"] as? Bool) ?? false
        if run.dry { return "would set \(oneLine(found)) to \(to)" + (confirm ? " and confirm" : "") }
        // A control that holds a number is asked for a number: given a word, Logic's tempo moved.
        let before = attribute(found.element, kAXValueAttribute) as? NSNumber
        if before != nil, Double("\(to)") == nil, (step["by_description"] as? Bool) != true { throw Trouble(message: "\(find.words) takes a number, not \"\(to)\": nothing was set") }
        // "by_description": true: "to" is what the control should SAY (a send knob says its level in
        // dB, "-12.1"), not its raw value. The raw value is searched for by halving, each try read back.
        if (step["by_description"] as? Bool) == true {
            // "within": how far off is still right; "nearest" takes the closest place the control has.
            let nearest = (step["within"] as? String) == "nearest"
            let within = nearest ? 0 : (step["within"] as? NSNumber)?.doubleValue ?? 0.5
            func words() -> String? { text(attribute(found.element, kAXValueDescriptionAttribute)) }
            // A knob of words ("1/4", "Off"): go through its places until it says the wanted one.
            let asked0 = saidNumber("\(to)")
            if nearest, asked0 == nil, let first = words() {
                if first.caseInsensitiveCompare("\(to)") == .orderedSame { return "already says \(first): \(oneLine(found))" }
                guard let lo = (attribute(found.element, kAXMinValueAttribute) as? NSNumber)?.doubleValue,
                      let hi = (attribute(found.element, kAXMaxValueAttribute) as? NSNumber)?.doubleValue, hi - lo >= 1, hi - lo <= 300 else {
                    throw Trouble(message: "\(find.words) says \(first) and does not go to \"\(to)\": it has too many places to go through, or another setting fixes it now. Nothing was set")
                }
                var heard: [String] = []
                for k in stride(from: lo, through: hi, by: 1) {
                    for _ in 0..<200 {
                        let was = (attribute(found.element, kAXValueAttribute) as? NSNumber)?.doubleValue
                        _ = AXUIElementSetAttributeValue(found.element, kAXValueAttribute as CFString, NSNumber(value: k))
                        if (attribute(found.element, kAXValueAttribute) as? NSNumber)?.doubleValue == was { break }
                    }
                    usleep(40_000)
                    let said = words() ?? ""
                    if said.caseInsensitiveCompare("\(to)") == .orderedSame { log("did  set to say \(said)  \(oneLine(found))"); return "set \(find.words) to say \(said)" }
                    if heard.last != said { heard.append(said) }
                }
                log("did  look for \(to) in vain  \(oneLine(found))")
                throw Trouble(message: "\(find.words) never says \"\(to)\" (it says: \(heard.prefix(40).joined(separator: ", ")))" + putBack(found.element, before))
            }
            let unit0 = saidNumber(words() ?? "")?.unit ?? ((words() ?? "").caseInsensitiveCompare("Off") == .orderedSame ? asked0?.unit ?? "" : "")
            guard let asked = asked0 else { throw Trouble(message: "by_description needs a number in \"to\"") }
            guard saidNumber(words() ?? "") != nil || (words() ?? "").caseInsensitiveCompare("Off") == .orderedSame else { throw Trouble(message: "\(find.words) does not say its value in numbers (\(words() ?? "it says nothing")): nothing was set") }
            guard asked.unit.isEmpty || unitFamily(asked.unit) == unitFamily(unit0) else { throw Trouble(message: "\(find.words) says \(words() ?? ""), not \(asked.unit): nothing was set") }
            // Everything is compared in the unit the control showed at the start: a knob may go from "990 ms" to "1.0 s".
            let goal = asked.number * unitSize(asked.unit.isEmpty ? unit0 : asked.unit) / unitSize(unit0)
            func says() -> Double? {
                // Some knobs rebuild their row when they move (Space Designer's Length): find the new one.
                if words() == nil { _ = waitFor(1.5) { forgetReading(); if let again = try? resolve(find) { found = again }; return words() != nil } }
                if words()?.caseInsensitiveCompare("Off") == .orderedSame { return -Double.infinity }   // under every number
                return words().flatMap(saidNumber).map { $0.number * unitSize($0.unit.isEmpty ? unit0 : $0.unit) / unitSize(unit0) }
            }
            guard var lo = (attribute(found.element, kAXMinValueAttribute) as? NSNumber)?.doubleValue,
                  var hi = (attribute(found.element, kAXMaxValueAttribute) as? NSNumber)?.doubleValue else { throw Trouble(message: "\(find.words) has no range to search") }
            if let now = says(), now == goal || abs(now - goal) <= within { return "already says \(words() ?? "\(now)"): \(oneLine(found))" }
            // Such knobs are quantised (a send knob has 128 places): search the places, not the raw range,
            // and give Logic a moment after each set before reading what the knob says.
            if nearest {
                // Each set moves such a knob one notch, however far away the value is. So walk towards the goal, in
                // strides that double until it is passed and then halve, and stay on the nearer side of it.
                func walk(_ up: Bool, _ notches: Int) -> Int {
                    var moved = 0
                    for _ in 0..<notches {
                        let was = attribute(found.element, kAXValueAttribute) as? NSNumber
                        _ = AXUIElementSetAttributeValue(found.element, kAXValueAttribute as CFString, NSNumber(value: up ? hi : lo))
                        if was == nil { _ = says(); continue }      // the row was built anew: says() finds it again
                        if (attribute(found.element, kAXValueAttribute) as? NSNumber) == was { break }
                        moved += 1
                    }
                    usleep(50_000)
                    return moved
                }
                var here = says() ?? -Double.infinity, stride = 1, passed = false
                for _ in 0..<200 where here != goal {
                    let up = here < goal
                    if walk(up, stride) == 0 { break }              // the end of its range
                    let next = says() ?? here
                    if (next < goal) != up || next == goal {
                        passed = true
                        if stride == 1 {
                            if abs(next - goal) > abs(here - goal) { _ = walk(!up, 1) }
                            here = says() ?? next
                            break
                        }
                    }
                    here = next
                    stride = passed ? max(1, stride / 2) : stride * 2
                }
                log("did  set to say \(to), says \(words() ?? "nothing")  \(oneLine(found))")
                // A goal that was never passed lies outside the knob's range.
                guard here == goal || passed else { throw Trouble(message: "\(find.words) should say \(to) but goes no further than \(words() ?? "\(here)")" + putBack(found.element, before)) }
                return "set \(find.words) to say \(words() ?? "\(here)")"
            }
            let places = (hi - lo) <= 1000 ? (hi - lo) : 127.0, unit = (hi - lo) / places, floor = lo
            func put(_ k: Double) -> Double {
                // One set moves the knob only part of the way: repeat until its raw value stops moving
                // (that is quick), then give what it says a moment to follow.
                func raw() -> Double { (attribute(found.element, kAXValueAttribute) as? NSNumber)?.doubleValue ?? 0 }
                var was = raw()
                for _ in 0..<200 {
                    _ = AXUIElementSetAttributeValue(found.element, kAXValueAttribute as CFString, NSNumber(value: floor + k * unit))
                    let now = raw()
                    if now == was { break }
                    was = now
                }
                usleep(80_000)
                let last = says() ?? -Double.infinity
                return last
            }
            var low = 0.0, high = places, best: (Double, Double)? = nil
            // Silence ("-∞") is no distance from anything: it is the lowest place or nowhere.
            if goal == -.infinity { best = (0, put(0)) }
            while low <= high, goal.isFinite {
                let k = ((low + high) / 2).rounded(.down), said = put(k)
                if best == nil || abs(said - goal) < abs(best!.1 - goal) { best = (k, said) }
                if abs(said - goal) <= min(within / 4, 0.05) { break }     // the nearest place, not only a near one
                if said < goal { low = k + 1 } else { high = k - 1 }
            }
            if let best = best, abs((says() ?? -Double.infinity) - best.1) > 0.01 { _ = put(best.0) }
            lo = 0; hi = 0
            let end = says() ?? -Double.infinity
            log("did  set to say \(to), says \(end)  \(oneLine(found))")
            guard end == goal || (end.isFinite && abs(end - goal) <= within) else { throw Trouble(message: "\(find.words) should say \(to) but says \(words() ?? "\(end)")" + putBack(found.element, before)) }
            return "set \(find.words) to say \(words() ?? "\(end)")"
        }
        // A control that already reads the value is left alone: Logic's tempo field, set to the tempo
        // it already has, falls to 5 bpm (seen on 13.0.1).
        if let goal = Double("\(to)"), attribute(found.element, kAXValueAttribute) is NSNumber, Double(value(of: found.element)) == goal {
            return "already \(to): \(oneLine(found))"
        }
        var newValue: AnyObject = "\(to)" as NSString
        if attribute(found.element, kAXValueAttribute) is NSNumber, let number = Double("\(to)") { newValue = NSNumber(value: number) }
        let result = AXUIElementSetAttributeValue(found.element, kAXValueAttribute as CFString, newValue)
        guard result == .success else { throw Trouble(message: "\(find.words) did not take the value (Accessibility error \(result.rawValue))") }
        // Logic's faders and knobs take a set as one step towards the value: keep stepping until
        // the control reads the value, or stops moving.
        if let goal = Double("\(to)"), attribute(found.element, kAXValueAttribute) is NSNumber {
            // A row Logic draws anew after each step (the Tempo List) takes its controls along: found again, or said to be gone.
            func reads() throws -> Double {
                if let number = Double(value(of: found.element)) { return number }
                forgetReading()
                if let again = try? resolve(find), let number = Double(value(of: again.element)) { found = again; return number }
                throw Trouble(message: "\(find.words) went away while it was set towards \(to): what it holds now is not known")
            }
            // -1 may be held as -1.0000000015 (Normalize Gain's level): that is there, and another set would step past it.
            func there(_ number: Double) -> Bool { abs(number - goal) <= 1e-6 * max(1, abs(goal)) }
            var last = try reads()
            var steps = 0
            while !there(last) && steps < 100_000 {      // the ruler's End Marker moves a beat at a time
                guard AXUIElementSetAttributeValue(found.element, kAXValueAttribute as CFString, NSNumber(value: goal)) == .success else { break }
                let now = try reads()
                if now == last { usleep(30_000); if try reads() == last { break } }
                let was = last
                last = try reads()
                if abs(last - goal) >= abs(was - goal) { break }    // no nearer: a beat past the bar's last wraps round and takes the bar along, and a digit swings between 120 and 121 on the way to 120.5
                steps += 1
            }
            // "up_to": true accepts the control stopping short of the value (a field Logic caps, such
            // as the end of a bounce at the end of the music); the result says where it stopped.
            if !there(last), (step["up_to"] as? Bool) == true {
                log("did  set towards \(to), stopped at \(value(of: found.element))  \(oneLine(found))")
                return "set \(find.words) towards \(to); \(appName) stopped it at \(value(of: found.element))"
            }
            guard there(last) else {
                let stopped = value(of: found.element)
                throw Trouble(message: "\(find.words) was set towards \(to) and stopped at \(stopped)" + putBack(found.element, before))
            }
        }
        log("did  set to \(to)  \(oneLine(found))")
        if confirm { try perform(found.element, kAXConfirmAction as String, find.words) }
        return "set \(find.words) to \(to)"
    case "select":
        // For things in a list that says which of its children are selected (Mixer strips).
        // The find may name something inside the strip (its name field: a strip's own
        // description can lag behind a rename); the strip is then the layout item around it.
        var found = try resolve(find)
        // A row of a list or outline (a file in an open panel): found by something in it, such as
        // its name field, and selected through the row's own "selected".
        if step["number"] == nil, step["values"] == nil, step["numbers"] == nil {
            var climb = found.element, rowAbove: AXUIElement?
            for _ in 0..<4 {
                if (attribute(climb, kAXRoleAttribute) as? String) == (kAXRowRole as String) { rowAbove = climb; break }
                guard let up = attribute(climb, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
                // swiftlint:disable:next force_cast
                climb = up as! AXUIElement
            }
            if let row = rowAbove {
                // Ableton Live takes a row's own "selected" and does nothing with it: there the list is told which row is selected, and
                // the browser then opens that section (seen on Live 12.4.17: no click, no key, Live hidden). Said again even when the row
                // is marked already: after a mere change of focus the mark moves and the content stays.
                if targetBundleID == "com.ableton.live", let up = attribute(row, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() {
                    // swiftlint:disable:next force_cast
                    let list = up as! AXUIElement
                    if run.dry { return "would select the row of \(oneLine(found))" }
                    let result = AXUIElementSetAttributeValue(list, kAXSelectedRowsAttribute as CFString, [row] as CFArray)
                    guard result == .success, waitFor(2, { ((attribute(list, kAXSelectedRowsAttribute) as? [AXUIElement]) ?? []).contains(row) }) else {
                        throw Trouble(message: "the row of \(find.words) could not be selected" + (result == .success ? "" : " (Accessibility error \(result.rawValue))"))
                    }
                    log("did  select row  \(oneLine(found))")
                    return "selected the row of \(oneLine(found))"
                }
                func rowSelected() -> Bool { (attribute(row, kAXSelectedAttribute) as? Bool) ?? false }
                if rowSelected() { return "already selected: the row of \(oneLine(found))" }
                if run.dry { return "would select the row of \(oneLine(found))" }
                let result = AXUIElementSetAttributeValue(row, kAXSelectedAttribute as CFString, kCFBooleanTrue)
                guard result == .success, waitFor(2, rowSelected) else {
                    throw Trouble(message: "the row of \(find.words) could not be selected" + (result == .success ? ": it does not take the selection, so it may be greyed (a file panel does that to a file just deleted and made again under the same name: close the panel and try again)" : " (Accessibility error \(result.rawValue))"))
                }
                log("did  select row  \(oneLine(found))")
                return "selected the row of \(oneLine(found))"
            }
        }
        // "numbers": "A-B": the find is the Mixer's list of strips, and strips A to B are selected
        // together (to delete a run of tracks at once). The next steps must check the headers.
        if let raw = step["numbers"] as? String {
            let ends = raw.split(separator: "-").compactMap { Int($0) }
            let strips = children(found.element).filter { (attribute($0, kAXRoleAttribute) as? String) == "AXLayoutItem" }
            guard ends.count == 2, ends[0] >= 1, ends[0] <= ends[1] else { throw Trouble(message: "numbers are A-B, not \"\(raw)\"") }
            let first = stripPlace(ends[0]), last = stripPlace(ends[1])
            guard last <= strips.count else { throw Trouble(message: "\(find.words) has \(strips.count) strips, no numbers \(raw)") }
            if run.dry { return "would select strips \(raw) together" }
            let result = AXUIElementSetAttributeValue(found.element, kAXSelectedChildrenAttribute as CFString, Array(strips[(first - 1)...(last - 1)]) as CFArray)
            guard result == .success else { throw Trouble(message: "strips \(raw) could not be selected together (Accessibility error \(result.rawValue))") }
            log("did  select together  strips \(raw)")
            return "asked \(appName) to select strips \(raw) together"
        }
        // "number": the find is then the Mixer's list of strips, and the strip is its Nth one
        // (for tracks that share a name). Strips stand in track order, but nothing here proves
        // it: the next step must check that header "Track N" became the selected one.
        if let raw = step["number"] {
            guard let number = Int("\(raw)") else { throw Trouble(message: "number is a whole number, not \"\(raw)\"") }
            let strips = children(found.element).filter { (attribute($0, kAXRoleAttribute) as? String) == "AXLayoutItem" }
            let place = stripPlace(number)
            guard place >= 1, place <= strips.count else { throw Trouble(message: "\(find.words) has \(strips.count) strips, no number \(number)") }
            found = (found.path + "/\(place - 1)", strips[place - 1])
        }
        for _ in 0..<4 where (attribute(found.element, kAXRoleAttribute) as? String) != "AXLayoutItem" {
            guard let up = attribute(found.element, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
            // swiftlint:disable:next force_cast
            found = (found.path.split(separator: "/").dropLast().joined(separator: "/"), up as! AXUIElement)
        }
        guard (attribute(found.element, kAXRoleAttribute) as? String) == "AXLayoutItem" else { throw Trouble(message: "\(find.words) is not in a Mixer strip") }
        // "values": several names at once. The find's value is then each of them in turn, and
        // all those strips are selected together (Logic arms every selected instrument track,
        // so they all sound from live MIDI).
        if let names = step["values"] as? [String], !names.isEmpty {
            var strips: [AXUIElement] = []
            for name in names {
                var one = find
                one.value = name
                var hit = try resolve(one)
                for _ in 0..<4 where (attribute(hit.element, kAXRoleAttribute) as? String) != "AXLayoutItem" {
                    guard let up = attribute(hit.element, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
                    // swiftlint:disable:next force_cast
                    hit = (hit.path, up as! AXUIElement)
                }
                strips.append(hit.element)
            }
            guard let parent = attribute(strips[0], kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else { throw Trouble(message: "the strips have no list around them") }
            if run.dry { return "would select \(names.count) strips together: \(names.joined(separator: ", "))" }
            // swiftlint:disable:next force_cast
            let result = AXUIElementSetAttributeValue(parent as! AXUIElement, kAXSelectedChildrenAttribute as CFString, strips as CFArray)
            guard result == .success else { throw Trouble(message: "the strips could not be selected together (Accessibility error \(result.rawValue))") }
            log("did  select together  \(names.joined(separator: ", "))")
            return "asked \(appName) to select \(names.count) strips together: \(names.joined(separator: ", "))"
        }
        func selected() -> Bool { (attribute(found.element, kAXSelectedAttribute) as? Bool) ?? false }
        if selected() { return "already selected: \(oneLine(found))" }
        // A region in a track's lane has its own "selected" that can be set (a Mixer strip has not:
        // it never reads as selected itself, and goes through its list below).
        var direct: DarwinBoolean = false
        if !run.dry, AXUIElementIsAttributeSettable(found.element, kAXSelectedAttribute as CFString, &direct) == .success, direct.boolValue,
           AXUIElementSetAttributeValue(found.element, kAXSelectedAttribute as CFString, kCFBooleanTrue) == .success, waitFor(1, selected) {
            log("did  select  \(oneLine(found))")
            return "selected \(oneLine(found))"
        }
        guard let parent = attribute(found.element, kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else {
            // The Mixer was drawn anew between the look and now (a plug-in's window has just closed): nothing was done yet, so look once more.
            if step["again"] == nil { Thread.sleep(forTimeInterval: 0.6); return try runStepOnce(given.merging(["again": true]) { $1 }, run) }
            throw Trouble(message: "\(find.words) has no list around it")
        }
        if run.dry { return "would select \(oneLine(found))" }
        // swiftlint:disable:next force_cast
        let result = AXUIElementSetAttributeValue(parent as! AXUIElement, kAXSelectedChildrenAttribute as CFString, [found.element] as CFArray)
        guard result == .success else { throw Trouble(message: "\(find.words) could not be selected (Accessibility error \(result.rawValue))") }
        log("did  select  \(oneLine(found))")
        // Logic answers "done" whether or not anything moved, and a Mixer strip never reads as
        // selected itself: the next step must check what was meant to follow (wait … selected).
        return "asked \(appName) to select \(oneLine(found))"
    case "choose":
        // A pop-up: open it, press the row with the wanted title, and see the value change.
        guard let wanted = step["to"] as? String else { throw Trouble(message: "choose needs \"to\"") }
        var found = try resolve(find)
        // "shows": "name": a pop-up with no value of its own, whose name is the value or ends in ", value".
        let byName = step["shows"] as? String == "name"
        func shown(_ element: AXUIElement) -> String {
            if !byName { return value(of: element) }
            return (describe(element).1 ?? "").components(separatedBy: ", ").last ?? ""
        }
        if shown(found.element).caseInsensitiveCompare(wanted) == .orderedSame { return "already \(wanted): \(oneLine(found))" }
        if run.dry { return "would open \(oneLine(found)) and choose \(wanted)" }
        func rows() -> [AXUIElement] { openMenuRows(near: found.element) }
        if bringIntoView(found.element) { Thread.sleep(forTimeInterval: 0.4); found = try resolve(find) }   // scrolled: the panel is drawn anew
        try perform(found.element, kAXPressAction as String, find.words)
        log("did  open pop-up  \(oneLine(found))")
        if !waitFor(0.6, { !rows().isEmpty }) {
            // Not a menu Accessibility can see: hold it open, read it, release on the row.
            let was = shown(found.element)
            do { _ = try heldMenu(found.element, find.words, choose: wanted) } catch { _ = closeMenu(near: found.element); throw error }
            let now = { ((try? resolve(find)).map { shown($0.element) } ?? "") }
            guard waitFor(timeout, { now().caseInsensitiveCompare(wanted) == .orderedSame }) else {
                let got = now()
                var message = "\(wanted) was released on in \(find.words) but its value reads \(got)"
                if got.caseInsensitiveCompare(was) != .orderedSame, let again = try? resolve(find) {
                    _ = try? heldMenu(again.element, find.words, choose: was)
                    message += "; put back to \(was): now \(now())"
                }
                throw Trouble(message: message)
            }
            log("did  choose \(wanted) by reading the menu  \(oneLine(found))")
            return "chose \(wanted) in \(find.words) (by reading its menu)"
        }
        // Live writes the chosen row with a check mark in its title ("✔ 44100").
        func title(_ row: AXUIElement) -> String { let t = text(attribute(row, kAXTitleAttribute)) ?? ""; return t.hasPrefix("✔ ") ? String(t.dropFirst(2)) : t }
        // A row that opens a submenu is no choice: pressing it only leaves the menu open.
        func opensSubmenu(_ row: AXUIElement) -> Bool { children(row).contains { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) } }
        var all = rows()
        func matching() -> [AXUIElement] { all.filter { title($0).caseInsensitiveCompare(wanted) == .orderedSame } }
        var hits = matching().filter { !opensSubmenu($0) }
        // A menu that has just opened may not have all its rows yet.
        if hits.isEmpty { _ = waitFor(0.5, { all = rows(); hits = matching().filter { !opensSubmenu($0) }; return !hits.isEmpty }) }
        if hits.isEmpty {   // submenus inside submenus (Articulation Set: Logic > Studio Strings > Studio Violins)
            all = openMenuRows(near: found.element, deep: 7)
            hits = matching().filter { !opensSubmenu($0) }
        }
        let titles = all.map(title)
        guard hits.count == 1 else {
            let inside = hits.isEmpty ? matching().first.map { row in children(row).flatMap(children).map(title).filter { !$0.isEmpty } } : nil
            _ = closeMenu(near: found.element)   // nothing is left open
            if let inside { throw Trouble(message: "\(wanted) in \(find.words) is a submenu, not a choice; name one of its rows: \(inside.joined(separator: ", "))") }
            throw Trouble(message: "\(find.words) has \(hits.count) rows called \"\(wanted)\" (rows: \(titles.filter { !$0.isEmpty }.joined(separator: ", ")))")
        }
        try perform(hits[0], kAXPressAction as String, "row \(wanted)")
        log("did  choose \(wanted)  \(oneLine(found))")
        // A menu button is a list of commands and has no value to read back: the next step checks.
        // "command": true: the row is a command in a pop-up of values ("Edit Articulation Set…"); the
        // pop-up keeps its value, so there is nothing to read back and the next step checks.
        if (step["command"] as? Bool) == true { return "chose the command \(wanted) in \(find.words)" }
        if (attribute(found.element, kAXRoleAttribute) as? String) == "AXMenuButton" {
            // Such a menu can stay drawn after a row deep inside took the press: see it closed.
            if !waitFor(1, { rows().isEmpty }) {
                for row in rows().prefix(1) {
                    if let menu = attribute(row, kAXParentAttribute), CFGetTypeID(menu) == AXUIElementGetTypeID() {
                        // swiftlint:disable:next force_cast
                        _ = AXUIElementPerformAction(menu as! AXUIElement, kAXCancelAction as CFString)
                    }
                }
                guard waitFor(1.5, { rows().isEmpty }) else { throw Trouble(message: "\(wanted) was chosen in the menu of \(find.words) but the menu did not close") }
            }
            return "chose \(wanted) in the menu of \(find.words)"
        }
        guard waitFor(timeout, { ((try? resolve(find)).map { shown($0.element) } ?? "").caseInsensitiveCompare(wanted) == .orderedSame }) else {
            _ = closeMenu(near: found.element)
            throw Trouble(message: "\(wanted) was chosen in \(find.words) but its value is \((try? resolve(find)).map { shown($0.element) } ?? "unreadable")")
        }
        // The pop-up shows the new value before the app has taken it: a window closed a few
        // milliseconds later lost the choice (Logic 13.0.1, Octave Offset and Sync Mode).
        Thread.sleep(forTimeInterval: 0.3)
        return "chose \(wanted) in \(find.words)"
    case "choose-path":
        // A button whose menu has submenus (a strip's setting button: Orchestral > Woodwinds >
        // Flute Solo). The open menu hangs nowhere in the tree; Logic reports it when asked what
        // is at the button's place, submenus included, and a row deep inside takes a press
        // without the submenus being opened on screen.
        guard let wanted = step["to"] as? String else { throw Trouble(message: "choose-path needs \"to\"") }
        var found = try resolve(find)
        let look = step["only_look"] as? String
        // "own_menu": true is for the menu a right-click shows, on a control that is no button (a Mixer strip).
        let opens = ((step["own_menu"] as? Bool) == true ? kAXShowMenuAction : kAXPressAction) as CFString
        if run.dry { return "would open \(oneLine(found)) and \(look.map { "check that \(wanted) is \($0)" } ?? "choose \(wanted)")" }
        // Far down a long list (Space Designer's Filter Mode) a press opens nothing until the row is in sight.
        if bringIntoView(found.element) { Thread.sleep(forTimeInterval: 0.4); found = try resolve(find) }
        guard frame(found.element) != nil else { throw Trouble(message: "\(find.words) has no place on screen") }
        let (_, root) = logic()
        func openMenu(wide: Bool = false) -> AXUIElement? {
            // Measured at every look: a Mixer that is still scrolling to its strip takes the button along.
            guard var box = frame(found.element) else { return nil }
            // A looped region is millions of points wide, a long one wider than the window: the menu opens on the part that shows.
            var pane: CGRect?
            if let raw = attribute(found.element, kAXWindowAttribute), CFGetTypeID(raw) == AXUIElementGetTypeID() {
                // swiftlint:disable:next force_cast
                pane = frame(raw as! AXUIElement)
            }
            let sticksOut = pane.map { !$0.contains(box) } ?? false
            if sticksOut, let pane, case let seen = box.intersection(pane), !seen.isEmpty { box = seen }
            // A pop-up in a plug-in's Controls view holds its open menu itself, wherever that is drawn.
            if let own = children(found.element).first(where: { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) }) { return own }
            // The menu opens over the button, or just below or above it when there is room there.
            // The thin bar between two plug-ins opens it at its right end.
            var points = [CGPoint(x: box.midX, y: box.midY), CGPoint(x: box.maxX - 26, y: box.midY),
                          CGPoint(x: box.midX, y: box.maxY + 24), CGPoint(x: box.midX, y: box.minY - 24), CGPoint(x: box.maxX + 24, y: box.midY), CGPoint(x: box.midX, y: box.midY + 24),
                          CGPoint(x: box.minX + 40, y: box.minY + 40)]          // a region's own menu opens at its start
            if wide { for x in stride(from: -280.0, through: 280, by: 40) { for y in stride(from: -280.0, through: 280, by: 40) { points.append(CGPoint(x: box.midX + x, y: box.midY + y)) } } }
            if wide, sticksOut, let pane { for x in stride(from: pane.minX + 20, to: pane.maxX, by: 40) { for y in stride(from: pane.minY + 20, to: pane.maxY, by: 40) { points.append(CGPoint(x: x, y: y)) } } }
            for point in points {
                var hit: AXUIElement?
                guard AXUIElementCopyElementAtPosition(root, Float(point.x), Float(point.y), &hit) == .success, var element = hit else { continue }
                for _ in 0..<4 {
                    if (attribute(element, kAXRoleAttribute) as? String) == (kAXMenuRole as String) { return element }
                    guard let up = attribute(element, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
                    // swiftlint:disable:next force_cast
                    element = up as! AXUIElement
                }
            }
            return nil
        }
        // The press answers only when the menu closes again, so its own result says nothing.
        // A menu left open from before is used as it is: a press would only close it.
        // The menu a right-click shows answers seconds later still, so it is asked for from the side.
        let holder = found.element, aside = (step["own_menu"] as? Bool) == true
        func ask() {
            if aside { DispatchQueue.global().async { _ = AXUIElementPerformAction(holder, opens) } } else { _ = AXUIElementPerformAction(holder, opens) }
        }
        if openMenu() == nil { ask() }
        log("did  open menu  \(oneLine(found))")
        var top: AXUIElement?
        if !waitFor(2, { top = openMenu(); return top != nil }) {
            // A press that lands while another menu is still fading out opens nothing: once more.
            ask()
            log("did  open menu again  \(oneLine(found))")
        }
        if top == nil, !waitFor(2, { top = openMenu(); return top != nil }) { top = openMenu(wide: true) }      // better found late than left open
        guard let menu = top else { throw Trouble(message: "\(find.words) was pressed but no menu opened at its place") }
        /// Closes the menu with nothing chosen and says whether it is gone. Logic's plug-in menu (the one with a
        /// search field) answers a cancel and stays open, and no other menu opens until it is gone: opening the
        /// app's own menu bar closes it, and that menu does take a cancel.
        func letGo() -> Bool {
            _ = AXUIElementPerformAction(menu, kAXCancelAction as CFString)
            if waitFor(1, { openMenu() == nil }) { return true }
            guard let bar = attribute(root, kAXMenuBarAttribute), CFGetTypeID(bar) == AXUIElementGetTypeID(),
                  // swiftlint:disable:next force_cast
                  let top = children(bar as! AXUIElement).dropFirst().first else { return false }
            DispatchQueue.global().async { _ = AXUIElementPerformAction(top, kAXPressAction as CFString) }
            usleep(400_000)
            for own in children(top) { _ = AXUIElementPerformAction(own, kAXCancelAction as CFString) }
            log("did  open and close the menu bar, to close a menu that takes no cancel")
            return waitFor(1.5, { openMenu() == nil })
        }
        func giveUp(_ message: String) -> Trouble {
            let closed = letGo()
            return Trouble(message: message + (closed ? " (the menu was closed again, nothing chosen)" : " (nothing chosen, but the menu is still open: close it before anything else)"))
        }
        var level = menu
        // A row may have " > " in its own name (Transposer's "Transpose > Scale"): then it is one row, not a way through submenus.
        let whole = children(menu).contains { text(attribute($0, kAXTitleAttribute)) == wanted }
        var parts = whole ? [wanted] : wanted.components(separatedBy: " > ")
        // "* > Compressor > Stereo": in whichever submenu Compressor stands. One in several of them is refused with the ways there are.
        // The menu's own rows do not count: Logic puts the plug-ins used last there a second time.
        if parts.count > 1, parts[0] == "*" {
            func ways(_ menu: AXUIElement, _ trail: [String]) -> [[String]] {
                children(menu).flatMap { row -> [[String]] in
                    guard let title = text(attribute(row, kAXTitleAttribute)), !title.isEmpty else { return [] }
                    let subs = trail.count < 3 && title != parts[1] ? children(row).filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) } : []
                    return (title == parts[1] && !trail.isEmpty ? [trail] : []) + subs.flatMap { ways($0, trail + [title]) }
                }
            }
            var found: [[String]] = []
            _ = waitFor(1, { found = ways(menu, []); return !found.isEmpty })
            guard found.count == 1 else { throw giveUp("\(parts[1]) stands in \(found.count) places of the menu of \(find.words)" + (found.isEmpty ? "" : ": " + found.map { ($0 + [parts[1]]).joined(separator: " > ") }.joined(separator: ", "))) }
            parts = found[0] + parts.dropFirst()
        }
        for (index, part) in parts.enumerated() {
            // A bus in use says where it leads ("Bus 3 → Aux 2"): it is still the row called "Bus 3".
            // And the rows past the first 32 stand in submenus called "33 - 64", "65 - 96" and so on.
            func named() -> [AXUIElement] {
                func rowsOf(_ menu: AXUIElement) -> [(AXUIElement, String)] { children(menu).map { ($0, text(attribute($0, kAXTitleAttribute)) ?? "") } }
                let own = rowsOf(level)
                let ranges = own.filter { $0.1.range(of: "^[0-9]+ - [0-9]+$", options: .regularExpression) != nil }
                let all = own + ranges.flatMap { children($0.0).filter { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) }.flatMap(rowsOf) }
                let exact = all.filter { $0.1 == part }
                return (exact.isEmpty ? all.filter { $0.1.hasPrefix(part + " → ") } : exact).map(\.0)
            }
            _ = waitFor(0.5, { !named().isEmpty })   // a menu that has just opened may not have all its rows yet
            let rows = named()
            // "if_there": a menu that has no such row is left as it was (an Audio Unit's view menu has no "Editor").
            if rows.isEmpty, index == parts.count - 1, (step["if_there"] as? Bool) == true {
                guard letGo() else { throw Trouble(message: "the menu of \(find.words) has no \(wanted) and did not close") }
                return "the menu of \(find.words) has no \(wanted): left as it was"
            }
            guard rows.count == 1 else {
                let titles = children(level).compactMap { row in text(attribute(row, kAXTitleAttribute)).map { $0.isEmpty || (text(attribute(row, "AXMenuItemMarkChar")) ?? "").isEmpty ? $0 : $0 + " [✓]" } }.filter { !$0.isEmpty }
                throw giveUp("the menu of \(find.words) has \(rows.count) rows called \"\(part)\" (rows: \(titles.joined(separator: ", ")))")
            }
            if index == parts.count - 1, let look {
                let state = look.hasSuffix("ticked") ? ((text(attribute(rows[0], "AXMenuItemMarkChar")) ?? "").isEmpty ? "unticked" : "ticked")
                    : ((attribute(rows[0], kAXEnabledAttribute) as? Bool) ?? true) ? "enabled" : "greyed"
                _ = letGo()
                guard state == look else { throw Trouble(message: "the check failed: \(wanted) in the menu of \(find.words) is \(state), not \(look)") }
                return "check passed: \(wanted) in the menu of \(find.words) is \(look)"
            }
            if index == parts.count - 1 {
                if let sub = children(rows[0]).first(where: { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) }) {
                    let inside = children(sub).compactMap { text(attribute($0, kAXTitleAttribute)) }.filter { !$0.isEmpty }
                    throw giveUp("\(wanted) in the menu of \(find.words) is a submenu, not a choice; name one of its rows: \(inside.joined(separator: ", "))")
                }
                guard AXUIElementPerformAction(rows[0], kAXPressAction as CFString) == .success else { throw giveUp("row \(part) did not take the press") }
            } else {
                guard let sub = children(rows[0]).first(where: { (attribute($0, kAXRoleAttribute) as? String) == (kAXMenuRole as String) }) else { throw giveUp("row \(part) has no submenu") }
                level = sub
            }
        }
        log("did  choose \(wanted)  \(oneLine(found))")
        // Until this menu has faded, Logic ignores a press on the next one.
        _ = waitFor(1.5, { openMenu() == nil })
        return "chose \(wanted) in the menu of \(find.words)"
    case "rows":
        // Opens a held menu, reads it, and lets go where it opened: the value stays as it was.
        let found = try resolve(find)
        if run.dry { return "would open \(oneLine(found)) and read its rows" }
        func look() throws -> [String] {
            // First the quiet way: press it and ask Logic for the open menu's rows, then close it.
            if (try? perform(found.element, kAXPressAction as String, find.words)) != nil {
                log("did  open pop-up (to read its rows)  \(oneLine(found))")
                var seen: [AXUIElement] = []
                if waitFor(0.6, { seen = openMenuRows(near: found.element); return !seen.isEmpty }) {
                    let titles = seen.map { text(attribute($0, kAXTitleAttribute)) ?? "—" }
                    guard closeMenu(near: found.element) else {
                        throw Trouble(message: "the menu of \(find.words) was read (\(titles.joined(separator: " | "))) but did not close")
                    }
                    return titles
                }
            }
            return try heldMenu(found.element, find.words, choose: nil).map(\.text)
        }
        var titles = try look()
        // "has" and "has_not": a row that must, or must not, be in the list. A row just made can come a moment late: looked for three times.
        let holds = { (row: String) in titles.contains { $0.caseInsensitiveCompare(row) == .orderedSame } }
        if let row = step["has_not"] as? String, holds(row) { throw Trouble(message: "the list of \(find.words) has a row \"\(row)\" already") }
        if let row = step["has"] as? String {
            for _ in 0..<2 where !holds(row) { Thread.sleep(forTimeInterval: 0.7); titles = try look() }
            if !holds(row) { throw Trouble(message: "the list of \(find.words) has no row \"\(row)\"") }
        }
        return "rows of \(find.words): " + titles.joined(separator: " | ")
    case "showmenu":
        // Asks the control for its own menu (what a right-click shows). The rows then appear as
        // controls of the app (in Live: MenuItem rows in a window of their own) for a press.
        let found = try resolve(find)
        if run.dry { return "would ask \(oneLine(found)) for its menu" }
        let result = AXUIElementPerformAction(found.element, kAXShowMenuAction as CFString)
        guard result == .success else { throw Trouble(message: "\(find.words) did not show a menu (Accessibility error \(result.rawValue))") }
        log("did  showmenu  \(oneLine(found))")
        return "asked \(oneLine(found)) for its menu"
    case "open":
        // What a double click does (a folder's row in a file panel: the panel goes into it).
        let found = try resolve(find)
        guard actions(found.element).contains("AXOpen") else { throw Trouble(message: "\(oneLine(found)) cannot be opened") }
        if run.dry { return "would open \(oneLine(found))" }
        let words = oneLine(found)
        // "error_ok" as with "press": a file panel opens the folder and reports an error.
        do { try perform(found.element, "AXOpen", find.words) } catch let trouble as Trouble {
            guard (step["error_ok"] as? Bool) == true, trouble.message.contains("Accessibility error") else { throw trouble }
            log("did  open (reported as failed: \(trouble.message))  \(words)")
            return "opened \(words) (\(appName) reported an error; going on)"
        }
        log("did  open  \(words)")
        return "opened \(words)"
    case "unfold", "fold":
        // An outline row with rows under it (a folder in a browser list): open or close it.
        let found = try resolve(find)
        let want = verb == "unfold"
        if run.dry { return "would \(verb) \(oneLine(found))" }
        if (attribute(found.element, "AXDisclosing") as? Bool) == want { return "\(oneLine(found)) was already \(want ? "open" : "closed")" }
        let result = AXUIElementSetAttributeValue(found.element, "AXDisclosing" as CFString, (want ? kCFBooleanTrue : kCFBooleanFalse)!)
        guard result == .success else { throw Trouble(message: "\(find.words) could not be \(verb)ed (Accessibility error \(result.rawValue))") }
        log("did  \(verb)  \(oneLine(found))")
        return "\(verb)ed \(oneLine(found))"
    case "pick":
        let long = try seekInLongList(find, sorted: (step["sorted"] as? Bool) ?? false)
        let found = try long?.0 ?? resolve(find)
        var row: AXUIElement? = found.element
        while let candidate = row, (attribute(candidate, kAXRoleAttribute) as? String) != (kAXRowRole as String) {
            guard let parent = attribute(candidate, kAXParentAttribute), CFGetTypeID(parent) == AXUIElementGetTypeID() else { row = nil; break }
            // swiftlint:disable:next force_cast
            row = (parent as! AXUIElement)
        }
        guard var row else { throw Trouble(message: "\(find.words) is not inside a table row") }
        if run.dry { return "would select the row of \(oneLine(found))" }
        // "beside": true selects the row next to it instead: Logic's Library acts only on another row than the last one it loaded.
        if (step["beside"] as? Bool) == true {
            guard let up = attribute(row, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { throw Trouble(message: "\(find.words) has no rows beside it") }
            // swiftlint:disable:next force_cast
            let rows = (attribute(up as! AXUIElement, kAXVisibleRowsAttribute) as? [AXUIElement]) ?? []
            guard rows.count > 1, let at = rows.firstIndex(of: row) else { throw Trouble(message: "\(find.words) has no rows beside it") }
            row = rows[at + 1 < rows.count ? at + 1 : at - 1]
        }
        // "keyboard": true also gives the row the app's keyboard, inside the app and without bringing it forward: some menu rows (Live's "Group Tracks")
        // are there only while a row of that list has it.
        if (step["keyboard"] as? Bool) == true {
            let result = AXUIElementSetAttributeValue(row, kAXFocusedAttribute as CFString, kCFBooleanTrue)
            guard result == .success, waitFor(1, { (attribute(row, kAXFocusedAttribute) as? Bool) == true }) else {
                throw Trouble(message: "the row of \(find.words) could not be given the keyboard (Accessibility error \(result.rawValue))")
            }
        }
        // "too": true keeps the rows that are selected already and adds this one.
        if (step["too"] as? Bool) == true {
            guard let up = attribute(row, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { throw Trouble(message: "\(find.words) is in no list that can be selected in") }
            // swiftlint:disable:next force_cast
            let table = up as! AXUIElement
            func chosen() -> [AXUIElement] { (attribute(table, kAXSelectedRowsAttribute) as? [AXUIElement]) ?? [] }
            let wanted = chosen().filter { $0 != row } + [row]
            let result = AXUIElementSetAttributeValue(table, kAXSelectedRowsAttribute as CFString, wanted as CFArray)
            guard result == .success else { throw Trouble(message: "the row of \(find.words) could not be selected beside the others (Accessibility error \(result.rawValue))") }
            let shown = waitFor(1, { let now = chosen(); return now.count == wanted.count && wanted.allSatisfy(now.contains) })
            log("did  pick row too  \(oneLine(found))")
            // Ableton Live takes every row and goes on reporting one: whoever uses this there asks Live itself what is selected.
            return "selected the row of \(find.words) too" + (shown ? ", \(wanted.count) rows in all" : " (the list itself reports \(chosen().count) selected: check in the app)")
        }
        var result = AXUIElementSetAttributeValue(row, kAXSelectedAttribute as CFString, kCFBooleanTrue)
        if result != .success, let table = attribute(row, kAXParentAttribute), CFGetTypeID(table) == AXUIElementGetTypeID() {
            // swiftlint:disable:next force_cast
            result = AXUIElementSetAttributeValue(table as! AXUIElement, kAXSelectedRowsAttribute as CFString, [row] as CFArray)
        }
        guard result == .success else { throw Trouble(message: "the row of \(find.words) could not be selected (Accessibility error \(result.rawValue))") }
        log("did  pick row  \(oneLine(found))")
        return "selected the row \((step["beside"] as? Bool) == true ? "beside" : "of") \(find.words)" + (long.map { ", the only one in \($0.rows) rows" } ?? "")
    default:
        throw Trouble(message: "no step called \"\(verb)\"")
    }
}

// MARK: - Recipes

func fill(_ thing: Any, _ arguments: [String: String]) throws -> Any {
    if let string = thing as? String {
        var out = string
        for (key, value) in arguments { out = out.replacingOccurrences(of: "{{\(key)}}", with: value) }
        if let open = out.range(of: "{{") { throw Trouble(message: "nothing was given for \(out[open.lowerBound...])") }
        return out
    }
    if let list = thing as? [Any] { return try list.map { try fill($0, arguments) } }
    if let map = thing as? [String: Any] { return try map.mapValues { try fill($0, arguments) } }
    return thing
}

/// The app's version as recipes record and compare it: the release number alone. Some apps add a build
/// stamp in brackets ("12.4.17 (2026-11-19_19ef3b958b)" for Ableton Live); it is left out, so a recipe
/// verified on 12.4.17 runs on every build that carries that number. `where` still shows the whole text.
func logicVersion() -> String {
    let (app, _) = logic()
    let whole = Bundle(url: app.bundleURL ?? URL(fileURLWithPath: "/"))?.infoDictionary?["CFBundleShortVersionString"] as? String ?? "?"
    return releaseNumber(whole)
}

func releaseNumber(_ version: String) -> String {
    guard let bracket = version.range(of: " (") else { return version }
    return String(version[..<bracket.lowerBound])
}

let toolVersion = "0.3.168"
let userRecipes = NSHomeDirectory() + "/Library/Application Support/AbleHands/recipes"
/// Set by --record: after a run that got through, the recipe is given this app version as verified.
var recordRun = false
/// Set by --report FILE: what each step found is also written there, as evidence for whoever reviews the recipe.
var reportFile: String?
var reportLines: [String] = []
var sayDepth = 0       // a recipe run by another says its lines further in
func say(_ line: String) { let line = String(repeating: "    ", count: sayDepth) + line; print(line); reportLines.append(line) }
func writeReport() {
    guard let reportFile else { return }
    try? (reportLines.joined(separator: "\n") + "\n").write(toFile: reportFile, atomically: true, encoding: .utf8)
}

// MARK: - Shared blocks

/// A step {"do": "use", "block": "NAME", "with": {"number": "3"}} stands for the steps of APP/blocks/NAME.json.
/// A block may use other blocks, but never itself. An argument of the block that "with" does not name is the
/// recipe's argument of the same name. The steps are put in when the recipe is read, so every check, the dry
/// run and the report see them in full.
struct Unfolded {
    var steps: [[String: Any]] = []
    var from: [(step: Int, block: String?)] = []   // for each step: its number in the recipe's own file, and the block it came from
    var marks: [String: String] = [:]              // each block the recipe itself uses: the mark of its steps now, in full
}

/// The steps as one line of text, the same however the file is laid out, without the notes (they change nothing).
/// checks/blocks.py writes the same line.
func plainText(_ thing: Any) -> String {
    if let text = thing as? String { return "\"" + text + "\"" }
    if let list = thing as? [Any] { return "[" + list.map(plainText).joined(separator: ",") + "]" }
    if let map = thing as? [String: Any] { return "{" + map.keys.filter { $0 != "note" }.sorted().map { $0 + ":" + plainText(map[$0]!) }.joined(separator: ",") + "}" }
    guard let number = thing as? NSNumber else { return "null" }
    if CFGetTypeID(number) == CFBooleanGetTypeID() { return number.boolValue ? "true" : "false" }
    return String(format: "%.10g", number.doubleValue)
}
func markOf(_ steps: [[String: Any]]) -> String {
    SHA256.hash(data: Data(plainText(steps).utf8)).prefix(4).map { String(format: "%02x", $0) }.joined()
}

/// Your own copy of a block (~/Library/Application Support/AbleHands/recipes/APP/blocks/NAME.json) comes before
/// the shipped one, as with recipes. A recipe that exists only among your own finds the shipped blocks of its app.
func blockFile(_ name: String, for recipeFile: String) -> String? {
    let parts = URL(fileURLWithPath: recipeFile).standardizedFileURL.pathComponents
    guard parts.count >= 3, !name.isEmpty, !name.contains("/") else { return nil }
    let folder = parts[parts.count - 2], above = parts[parts.count - 3]
    let app = folder == "recipes" ? above : folder
    let root = URL(fileURLWithPath: Bundle.main.executablePath ?? CommandLine.arguments[0]).resolvingSymlinksInPath().deletingLastPathComponent().deletingLastPathComponent().path
    let shipped = folder == "recipes" ? NSString.path(withComponents: Array(parts.dropLast(2))) + "/blocks" : root + "/apps/\(app)/blocks"
    let places = (ProcessInfo.processInfo.environment["HANDS_SHIPPED_RECIPES"] == "1" ? [] : [userRecipes + "/\(app)/blocks"]) + [shipped]
    return places.map { $0 + "/\(name).json" }.first { FileManager.default.fileExists(atPath: $0) }
}

/// Puts "with" into a block's step, all names at once: a value may itself be one of the recipe's {{arguments}}.
func putIn(_ thing: Any, _ with: [String: String]) -> Any {
    if let list = thing as? [Any] { return list.map { putIn($0, with) } }
    if let map = thing as? [String: Any] { return map.mapValues { putIn($0, with) } }
    guard let text = thing as? String, text.contains("{{") else { return thing }
    var out = "", rest = Substring(text)
    while let open = rest.range(of: "{{"), let shut = rest.range(of: "}}", range: open.upperBound..<rest.endIndex) {
        out += rest[..<open.lowerBound]
        out += with[String(rest[open.upperBound..<shut.lowerBound])] ?? String(rest[open.lowerBound..<shut.upperBound])
        rest = rest[shut.upperBound...]
    }
    return out + rest
}

func unfold(_ own: [[String: Any]], of recipeFile: String, inside trail: [String] = []) throws -> Unfolded {
    var out = Unfolded()
    for (index, step) in own.enumerated() {
        if (step["do"] as? String) == "each", let inner = step["steps"] as? [[String: Any]] {      // blocks inside a repetition
            let whole = try unfold(inner, of: recipeFile, inside: trail)
            var full = step; full["steps"] = whole.steps
            out.marks.merge(whole.marks) { $1 }; out.steps.append(full); out.from.append((index + 1, nil)); continue
        }
        guard (step["do"] as? String) == "use" else { out.steps.append(step); out.from.append((index + 1, nil)); continue }
        let at = (trail.isEmpty ? "" : "the block \(trail.joined(separator: " > ")), ") + "step \(index + 1)"
        if let odd = step.keys.sorted().first(where: { !["do", "block", "with", "note"].contains($0) }) { throw Trouble(message: "\(at): \"use\" takes a block and \"with\", not \"\(odd)\"") }
        guard let name = step["block"] as? String else { throw Trouble(message: "\(at): \"use\" needs a \"block\"") }
        if trail.contains(name) { throw Trouble(message: "\(at): the block \(name) ends up using itself") }
        guard let file = blockFile(name, for: recipeFile) else { throw Trouble(message: "\(at): there is no block \"\(name)\" for this app") }
        guard let data = FileManager.default.contents(atPath: file), let block = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
              let steps = block["steps"] as? [[String: Any]], !steps.isEmpty else { throw Trouble(message: "\(file) is not a block (JSON with \"steps\")") }
        let with = step["with"] as? [String: String] ?? [:]
        if step["with"] != nil, step["with"] as? [String: String] == nil { throw Trouble(message: "\(at): the values of \"with\" are texts") }
        if let odd = with.keys.sorted().first(where: { !(block["needs"] as? [String] ?? []).contains($0) }) { throw Trouble(message: "\(at): the block \(name) does not take \(odd)") }
        // The mark is of the block's steps in full, so it also changes with every block inside it.
        let whole = try unfold(steps, of: recipeFile, inside: trail + [name])
        out.marks[name] = markOf(whole.steps)
        for (inner, from) in zip(whole.steps, whole.from) {
            // swiftlint:disable:next force_cast
            out.steps.append(putIn(inner, with) as! [String: Any]); out.from.append((index + 1, name + (from.block.map { " > \($0)" } ?? "")))
        }
    }
    return out
}

/// Whether an entry of "verified" still counts: the blocks the recipe uses are as they were on that run. A block
/// that was changed since leaves every recipe that uses it unproven until it is run again.
func stillCounts(_ entry: Any, _ marks: [String: String]) -> Bool {
    let then = (entry as? [String: Any])?["blocks"] as? [String: String] ?? [:]
    return marks.allSatisfy { then[$0.key] == $0.value }
}

// MARK: - Actions made of actions

/// Two steps make a recipe out of others, to any depth:
/// {"do": "run", "recipe": "NAME", "with": {...}} runs another recipe of the app whole, with its own guards, proof and
/// clean-up. The name may hold an {{argument}} when "one_of" lists the recipes it can be. As with a block, an argument that "with" does not name is this recipe's argument of the same name.
/// {"do": "each", "of": LIST, "gives": ["bar", "value"], "steps": [...]} does its steps once for every item of a list. LIST
/// stands in the recipe or is an argument holding JSON; every item gives exactly the named values, and a value may be a list again.
/// All of it is worked out and checked before the first step is done.
func recipeBeside(_ name: String, _ recipeFile: String) -> String? {
    let parts = URL(fileURLWithPath: recipeFile).standardizedFileURL.pathComponents
    guard parts.count >= 3, !name.isEmpty, !name.contains("/") else { return nil }
    let folder = parts[parts.count - 2], app = folder == "recipes" ? parts[parts.count - 3] : folder
    let root = URL(fileURLWithPath: Bundle.main.executablePath ?? CommandLine.arguments[0]).resolvingSymlinksInPath().deletingLastPathComponent().deletingLastPathComponent().path
    let places = (ProcessInfo.processInfo.environment["HANDS_SHIPPED_RECIPES"] == "1" ? [] : [userRecipes + "/\(app)"])
        + [folder == "recipes" ? NSString.path(withComponents: Array(parts.dropLast())) : root + "/apps/\(app)/recipes"]
    return places.map { $0 + "/\(name).json" }.first { FileManager.default.fileExists(atPath: $0) }
}

/// What a "run" step stands for now: the recipe's file, what it holds, and its arguments.
func called(_ step: [String: Any], _ arguments: [String: String], from recipeFile: String) throws -> (name: String, file: String, recipe: [String: Any], arguments: [String: String]) {
    if let odd = step.keys.sorted().first(where: { !["do", "recipe", "one_of", "with", "note"].contains($0) }) { throw Trouble(message: "\"run\" takes a recipe, \"one_of\" and \"with\", not \"\(odd)\"") }
    guard let raw = step["recipe"] as? String, let name = try fill(raw, arguments) as? String else { throw Trouble(message: "\"run\" needs a \"recipe\"") }
    // A name put together from an argument reaches only the recipes the step names.
    if raw.contains("{{") {
        guard let allowed = step["one_of"] as? [String] else { throw Trouble(message: "\"run\" with a name from an argument needs \"one_of\", the recipes it can be") }
        if !allowed.contains(name) { throw Trouble(message: "\(name) is not one of \(allowed.joined(separator: ", "))") }
    }
    guard let file = recipeBeside(name, recipeFile) else { throw Trouble(message: "there is no recipe \"\(name)\" for this app") }
    guard let data = FileManager.default.contents(atPath: file), let recipe = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any], recipe["steps"] is [[String: Any]] else { throw Trouble(message: "\(file) is not a recipe (JSON with \"steps\")") }
    guard var given = try fill(step["with"] ?? [String: String](), arguments) as? [String: String] else { throw Trouble(message: "the values of \"with\" are texts") }
    let needs = recipe["needs"] as? [String] ?? []
    if let odd = given.keys.sorted().first(where: { !needs.contains($0) }) { throw Trouble(message: "the recipe \(name) does not take \(odd)") }
    for need in needs where given[need] == nil { given[need] = arguments[need] }
    let missing = needs.filter { given[$0] == nil }
    if !missing.isEmpty { throw Trouble(message: "the recipe \(name) needs \(missing.joined(separator: ", "))") }
    return (name, file, recipe, given)
}

/// The items of an "each" step, every value as text (a list inside an item as JSON, for an "each" further in).
func itemsOf(_ step: [String: Any], _ arguments: [String: String]) throws -> [[String: String]] {
    if let odd = step.keys.sorted().first(where: { !["do", "of", "gives", "steps", "note"].contains($0) }) { throw Trouble(message: "\"each\" takes of, gives and steps, not \"\(odd)\"") }
    guard let gives = step["gives"] as? [String], !gives.isEmpty, let steps = step["steps"] as? [[String: Any]], !steps.isEmpty else { throw Trouble(message: "\"each\" needs \"gives\", the names of the values in an item, and \"steps\"") }
    var list = step["of"]
    if let text = list as? String { list = try JSONSerialization.jsonObject(with: Data((try fill(text, arguments) as? String ?? "").utf8), options: [.fragmentsAllowed]) }
    guard let items = list as? [[String: Any]] else { throw Trouble(message: "\"each\" goes through a list of items, such as [{\"\(gives[0])\": \"…\"}]") }
    return try items.enumerated().map { index, item in
        if Set(item.keys) != Set(gives) { throw Trouble(message: "item \(index + 1) gives \(item.keys.sorted().joined(separator: ", ")) and not \(gives.sorted().joined(separator: ", "))") }
        return try item.mapValues { value in
            if let text = value as? String { return try fill(text, arguments) as? String ?? text }
            if let number = value as? NSNumber { return CFGetTypeID(number) == CFBooleanGetTypeID() ? (number.boolValue ? "1" : "0") : number.stringValue }
            guard value is [Any], let data = try? JSONSerialization.data(withJSONObject: value, options: [.sortedKeys, .withoutEscapingSlashes]) else { throw Trouble(message: "item \(index + 1): a value is a text, a number, true or false, or a list") }
            return String(data: data, encoding: .utf8) ?? ""
        }
    }
}
func shownItem(_ item: [String: String]) -> String { item.sorted { $0.key < $1.key }.map { "\($0.key)=\($0.value.count > 40 ? String($0.value.prefix(40)) + "…" : $0.value)" }.joined(separator: ", ") }

/// How many ticks a bar has: 3840 in 4/4, by the time signature in Logic's control bar. A song that changes its signature on
/// the way is not covered: the recipes check what Logic makes of the place. 3840 when the control bar does not show it.
func ticksInABar(_ signature: String?) -> Int {
    let parts = (signature ?? "").split(separator: "/").compactMap { Int($0) }
    guard parts.count == 2, (1...99).contains(parts[0]), [1, 2, 4, 8, 16, 32].contains(parts[1]) else { return 3840 }
    return parts[0] * 3840 / parts[1]
}
func signatureShown() -> String? {
    var find = Find(); find.kind = "PopUpButton"; find.name = "Time Signature"
    var bar = Find(); bar.kind = "Toolbar"; bar.name = "Control Bar"; find.scopes = [bar]
    guard targetBundleID == logicBundleID, let found = try? resolve(find) else { return nil }
    return value(of: found.element)
}

/// The values the tool gives a recipe itself. A recipe inside another gets its own, read when its turn comes:
/// by then there may be more tracks.
func withOwnValues(_ given: [String: String], for file: String, _ run: Run) -> [String: String] {
    var out = given
    // {{home_folder}}: the name of the user's home folder, as the sidebar of an open panel shows it.
    if out["home_folder"] == nil { out["home_folder"] = (NSHomeDirectory() as NSString).lastPathComponent }
    if out["project"] == nil, let project = run.project { out["project"] = project }
    // {{X_position}} for every argument X that ends in "bar" and is a whole number: Logic's own
    // number for the start of that bar (bar 1 stands at 34560 + 3840 ticks in every time signature,
    // a bar has 3840 of them in 4/4, and the sliders count in 1/2^32 of a tick).
    let long = given.contains { $0.key.hasSuffix("bar") && Int($0.value) != nil } ? ticksInABar(signatureShown()) : 3840
    for (key, value) in given where key.hasSuffix("bar") {
        if let bar = Int(value) {
            out[key + "_position"] = String((38400 + (bar - 1) * long) * 4_294_967_296)
            // {{X_last_tick}}: the last place before that bar, for a range that must not take what stands on it.
            out[key + "_last_tick"] = String((38400 + (bar - 1) * long - 1) * 4_294_967_296)
            // {{X_on_ruler}}: the same counted from bar 1, as the ruler's End Marker does.
            out[key + "_on_ruler"] = String((bar - 1) * long * 4_294_967_296)
        }
    }
    // {{X_length}} for every argument X that ends in "ticks": that many ticks in Logic's own number (240 are a sixteenth).
    for (key, value) in given where key.hasSuffix("ticks") {
        if let ticks = Int(value), (0...1_000_000).contains(ticks) { out[key + "_length"] = String(ticks * 4_294_967_296) }
    }
    // {{next_track}}: the number a newly added track will get (tracks in the header now, plus one).
    // {{last_track}}: the number of the last track now (a new track is added below the selected one).
    // Read only for a recipe that uses them.
    let whole = FileManager.default.contents(atPath: file).flatMap { (try? JSONSerialization.jsonObject(with: $0)) as? [String: Any] } ?? [:]
    let own = whole["steps"] as? [[String: Any]] ?? []
    // "check" names an argument without braces: "last_track <= last".
    let text = plainText((try? unfold(own, of: file).steps) ?? own) + (whole["check"] as? [String] ?? []).joined(separator: " ").split(separator: " ").map { "\($0)}}" }.joined()
    guard text.contains("next_track}}") || text.contains("last_track}}"), out["next_track"] == nil || out["last_track"] == nil else { return out }
    projectText = run.project
    let header = searchNearest(windowsRead(), try! Find(["kind": "Group", "name": "Tracks header"]))
    let tracks = header.flatMap { search([$0], try! Find(["kind": "LayoutItem", "name_has": "Track "])) }.filter { ($0.name ?? "").hasPrefix("Track ") }
    if out["next_track"] == nil { out["next_track"] = String(tracks.count + 1) }
    if out["last_track"] == nil { out["last_track"] = String(tracks.count) }
    forgetReading()
    return out
}

/// The whole tree of what would be done, as lines. Every recipe in it is handed to `visit` with its arguments. Needs no app.
func outline(_ steps: [[String: Any]], _ arguments: [String: String], of file: String, inside trail: [String], visit: (String, [String: String]) throws -> Void = { _, _ in }) throws -> [String] {
    var out: [String] = [], plain = 0
    func told() { if plain > 0 { out.append("\(plain) step\(plain == 1 ? "" : "s")"); plain = 0 } }
    for (index, step) in steps.enumerated() {
        do {
            switch step["do"] as? String {
            case "run":
                told()
                let it = try called(step, arguments, from: file)
                if trail.contains(it.name) { throw Trouble(message: "the recipe \(it.name) ends up running itself") }
                // swiftlint:disable:next force_cast
                let whole = try unfold(it.recipe["steps"] as! [[String: Any]], of: it.file)
                out.append("run \(it.name)" + (it.arguments.isEmpty ? "" : "  " + shownItem(it.arguments)))
                out += try outline(whole.steps, it.arguments, of: it.file, inside: trail + [it.name], visit: visit).map { "  " + $0 }
                try visit(it.file, it.arguments)
            case "each":
                told()
                for item in try itemsOf(step, arguments) {
                    out.append("for \(shownItem(item))")
                    // swiftlint:disable:next force_cast
                    out += try outline(step["steps"] as! [[String: Any]], arguments.merging(item) { $1 }, of: file, inside: trail, visit: visit).map { "  " + $0 }
                }
            default: plain += 1
            }
        } catch let trouble as Trouble { throw Trouble(message: "step \(index + 1): \(trouble.message)") }
        catch { throw Trouble(message: "step \(index + 1): the list is not JSON") }
    }
    told()
    return out
}
func madeOfOthers(_ steps: [[String: Any]]) -> Bool { steps.contains { ["run", "each"].contains($0["do"] as? String ?? "") } }
/// The steps with those inside every "each" in their place.
func flat(_ steps: [[String: Any]]) -> [[String: Any]] { steps.flatMap { ($0["do"] as? String) == "each" ? flat($0["steps"] as? [[String: Any]] ?? []) : [$0] } }
/// A recipe proves itself with an "expect" at its end, or with a recipe that does.
func endsProven(_ steps: [[String: Any]]) -> Bool { ["expect", "run"].contains(flat(steps).last?["do"] as? String ?? "") }

/// `hands plan RECIPE --arg …`: everything the recipe would do, the recipes inside it in full. Needs no app.
func showPlan(_ words: [String]) {
    guard let file = words.first else { fail("plan needs a recipe") }
    guard let data = FileManager.default.contents(atPath: file), let recipe = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
          let own = recipe["steps"] as? [[String: Any]] else { fail("\(file) is not a recipe (JSON with \"steps\")") }
    var given: [String: String] = [:], rest = words.dropFirst()
    while let word = rest.popFirst() {
        guard word == "--arg", let pair = rest.popFirst(), let cut = pair.firstIndex(of: "=") else { fail("plan takes a recipe and --arg key=value") }
        given[String(pair[..<cut])] = String(pair[pair.index(after: cut)...])
    }
    let missing = (recipe["needs"] as? [String] ?? []).filter { given[$0] == nil }
    if !missing.isEmpty { fail("give --arg for \(missing.joined(separator: ", "))") }
    let name = URL(fileURLWithPath: file).deletingPathExtension().lastPathComponent
    do { print(try outline(try unfold(own, of: file).steps, given, of: file, inside: [name]).joined(separator: "\n")) }
    catch { fail((error as? Trouble)?.message ?? "\(error)") }
}

/// `hands steps RECIPE`: the recipe's steps with its blocks put in, and whether its proof still counts. Needs no app.
func showSteps(_ file: String) {
    guard let data = FileManager.default.contents(atPath: file), let recipe = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
          let own = recipe["steps"] as? [[String: Any]] else { fail("\(file) is not a recipe (JSON with \"steps\")") }
    do {
        let whole = try unfold(own, of: file)
        for (index, step) in whole.steps.enumerated() {
            let from = whole.from[index]
            print("\(index + 1)/\(whole.steps.count)  \(from.block.map { "[\($0)] " } ?? "")\(plainText(step))")
        }
        for (name, mark) in whole.marks.sorted(by: { $0.key < $1.key }) { print("block \(name) \(mark)") }
        let counts = verifiedVersions(recipe, whole.marks)
        print("proven on: \(counts.isEmpty ? "nothing yet" : counts.joined(separator: ", "))")
    } catch let trouble as Trouble { fail(trouble.message) } catch { fail("\(error)") }
}

/// The versions of the app a recipe was seen to work on. "verified" is a list with one entry per
/// version ({"app": "13.0.1", "macos": "27.2", "date": "2026-12-22"}); the older "verified_on":
/// "13.0.1" is still read. A recipe runs on any version in the list.
func verifiedVersions(_ recipe: [String: Any], _ marks: [String: String]) -> [String] {
    var out: [String] = []
    if let one = recipe["verified_on"] as? String, marks.isEmpty { out.append(one) }
    for entry in (recipe["verified"] as? [Any]) ?? [] where stillCounts(entry, marks) {
        if let version = entry as? String { out.append(version) }
        else if let version = (entry as? [String: Any])?["app"] as? String { out.append(version) }
    }
    return out.map(releaseNumber)
}

/// Where the user's own copy of a shipped recipe lives: .../APP/recipes/NAME.json has its place at
/// ~/Library/Application Support/AbleHands/recipes/APP/NAME.json, outside the tool's folder, so a
/// repaired recipe survives an update of the tool. nil for a file that is not in a recipes folder.
func usersCopy(of file: String) -> String? {
    let parts = URL(fileURLWithPath: file).standardizedFileURL.pathComponents
    guard parts.count >= 3, parts[parts.count - 2] == "recipes" else { return nil }
    return userRecipes + "/" + parts[parts.count - 3] + "/" + parts[parts.count - 1]
}

/// Writes this app version into the recipe as verified, leaving the rest of the file as it is.
func record(_ file: String, _ version: String, _ marks: [String: String]) -> String {
    var file = file
    // A recipe inside an installed plugin is replaced on the next update: the user's copy is recorded instead.
    if file.contains("/.claude/plugins/"), let mine = usersCopy(of: file) {
        do {
            try FileManager.default.createDirectory(atPath: (mine as NSString).deletingLastPathComponent, withIntermediateDirectories: true)
            if !FileManager.default.fileExists(atPath: mine) { try FileManager.default.copyItem(atPath: file, toPath: mine) }
            file = mine
        } catch { return "not recorded: could not make your copy at \(mine)" }
    }
    guard var text = try? String(contentsOfFile: file, encoding: .utf8) else { return "not recorded: \(file) did not read" }
    let os = ProcessInfo.processInfo.operatingSystemVersion
    let day = DateFormatter(); day.dateFormat = "yyyy-MM-dd"
    let entry = "{\"app\": \"\(version)\", \"macos\": \"\(os.majorVersion).\(os.minorVersion)\", \"date\": \"\(day.string(from: Date()))\""
        + (marks.isEmpty ? "" : ", \"blocks\": {" + marks.sorted { $0.key < $1.key }.map { "\"\($0.key)\": \"\($0.value)\"" }.joined(separator: ", ") + "}") + "}"
    func first(_ pattern: String) -> NSTextCheckingResult? {
        (try? NSRegularExpression(pattern: pattern))?.firstMatch(in: text, range: NSRange(text.startIndex..., in: text))
    }
    if let list = first("\"verified\"\\s*:\\s*\\[([^\\]]*)\\]"), let whole = Range(list.range, in: text), let inside = Range(list.range(at: 1), in: text) {
        var had = text[inside].trimmingCharacters(in: .whitespacesAndNewlines)
        // An entry for this version that a changed block has overtaken gives way to the new one.
        let entries = ((try? JSONSerialization.jsonObject(with: Data("[\(had)]".utf8))) as? [Any]) ?? []
        let kept = entries.filter { stillCounts($0, marks) || (($0 as? String) ?? ($0 as? [String: Any])?["app"] as? String).map(releaseNumber) != version }
        if kept.count < entries.count {
            had = kept.compactMap { (try? JSONSerialization.data(withJSONObject: $0, options: [.fragmentsAllowed, .sortedKeys, .withoutEscapingSlashes])).flatMap { String(data: $0, encoding: .utf8) } }.joined(separator: ", ")
        }
        text.replaceSubrange(whole, with: "\"verified\": [" + (had.isEmpty ? "" : had + ", ") + entry + "]")
    } else if let old = first("\"verified_on\"\\s*:\\s*\"([^\"]*)\""), let whole = Range(old.range, in: text), let was = Range(old.range(at: 1), in: text) {
        text.replaceSubrange(whole, with: "\"verified\": [{\"app\": \"\(text[was])\"}, " + entry + "]")
    } else if let steps = text.range(of: "\"if_it_fails\"").flatMap({ $0.lowerBound < (text.range(of: "\"steps\"")?.lowerBound ?? text.startIndex) ? $0 : nil }) ?? text.range(of: "\"steps\"") {
        let indent = String(text[..<steps.lowerBound].reversed().prefix { $0 == " " || $0 == "\t" })
        text.insert(contentsOf: "\"verified\": [" + entry + "],\n" + indent, at: steps.lowerBound)
    } else { return "not recorded: the file has no \"steps\"" }
    guard let after = (try? JSONSerialization.jsonObject(with: Data(text.utf8))) as? [String: Any], verifiedVersions(after, marks).contains(version) else {
        return "not recorded: the file would no longer read (nothing was written)"
    }
    do { try text.write(toFile: file, atomically: true, encoding: .utf8) } catch { return "not recorded: \(file) could not be written" }
    return "recorded as verified on \(appName) \(version) in \(file)"
}

func runRecipe(_ file: String, _ arguments: [String: String], _ run: Run, firstRun: Bool, allowFinal: Bool = false, onlyCheck: Bool = false) -> Int32 {
    var file = file
    var own = ""
    if let mine = usersCopy(of: file), mine != URL(fileURLWithPath: file).standardizedFileURL.path,
       FileManager.default.fileExists(atPath: mine), ProcessInfo.processInfo.environment["HANDS_SHIPPED_RECIPES"] != "1" {
        file = mine; own = "  (your own copy: \(mine))"
    }
    guard let data = FileManager.default.contents(atPath: file),
          let recipe = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
          let ownSteps = recipe["steps"] as? [[String: Any]], !ownSteps.isEmpty else { fail("\(file) is not a recipe (JSON with \"steps\")") }
    let name = (recipe["name"] as? String) ?? file
    let whole: Unfolded
    do { whole = try unfold(ownSteps, of: file) } catch { fail("\(name): \((error as? Trouble)?.message ?? "\(error)")") }
    let rawSteps = whole.steps
    let verified = verifiedVersions(recipe, whole.marks)
    if let id = recipe["app"] as? String { target(id) }   // a recipe may name the app it is for
    let version = logicVersion()
    let endsInCheck = endsProven(rawSteps)
    if !endsInCheck && !verified.isEmpty { fail("\(name): a verified recipe must end in a check (\"expect\")") }
    // Keys are only sent where the recipe goes on to read the app back.
    let flatSteps = flat(rawSteps)
    if let last = flatSteps.lastIndex(where: { ["type", "key"].contains($0["do"] as? String ?? "") }),
       !flatSteps.dropFirst(last + 1).contains(where: { ["expect", "wait"].contains($0["do"] as? String ?? "") }) {
        fail("\(name): a recipe that sends keys must check the app after the last one (\"expect\" or \"wait\")")
    }
    // An argument the recipe never uses is a mistake (a misspelled name, or a belief that the recipe
    // looks at something it does not): said before any step, not passed over.
    let text = (String(data: data, encoding: .utf8) ?? "") + plainText(rawSteps)
    let listed = recipe["needs"] as? [String] ?? []
    let builtIn = ["project", "home_folder", "next_track", "last_track"]
    let unused = arguments.keys.filter { key in !builtIn.contains(key) && !key.hasSuffix("_position") && !key.hasSuffix("_on_ruler") && !key.hasSuffix("_last_tick") && !key.hasSuffix("_length") && !listed.contains(key) && !["", "_position", "_on_ruler", "_last_tick", "_length"].contains { text.contains("{{\(key)\($0)}}") } }
    if !unused.isEmpty { fail("\(name): this recipe does not use \(unused.sorted().joined(separator: ", "))") }
    // A missing one would only be noticed at the step that uses it, with the earlier steps already done.
    let missing = listed.filter { arguments[$0] == nil }
    if !missing.isEmpty { fail("\(name): give --arg for \(missing.joined(separator: ", "))") }
    // Nor a bar that is no whole number: move-region would find that out with the region already cut.
    if let bad = arguments.keys.sorted().first(where: { ($0 == "bar" || $0.hasSuffix("_bar")) && Int(arguments[$0] ?? "") == nil }) { fail("\(name): \(bad) is a whole number, not \"\(arguments[bad] ?? "")\"") }
    // So is every argument that says which one, by place ("nth") or by track number.
    func places(_ part: Any) -> [String] {
        if let list = part as? [Any] { return list.flatMap(places) }
        guard let fields = part as? [String: Any] else { return [] }
        return fields.flatMap { key, value -> [String] in
            if ["nth", "number"].contains(key), let text = value as? String, text.hasPrefix("{{"), text.hasSuffix("}}") { return [String(text.dropFirst(2).dropLast(2))] }
            return places(value)
        }
    }
    if let bad = Set(places(rawSteps)).sorted().first(where: { !builtIn.contains($0) && arguments[$0] != nil && (Int(arguments[$0]!) ?? 0) < 1 }) { fail("\(name): \(bad) is a whole number from 1, not \"\(arguments[bad]!)\"") }
    // What a switch is to become is on or off: anything else pressed it and then failed.
    func switches(_ part: Any) -> [String] {
        if let list = part as? [Any] { return list.flatMap(switches) }
        guard let fields = part as? [String: Any] else { return [] }
        return fields.flatMap { key, value -> [String] in
            if key == "is", let text = value as? String, text.hasPrefix("{{"), text.hasSuffix("}}") { return [String(text.dropFirst(2).dropLast(2))] }
            return switches(value)
        }
    }
    if let bad = Set(switches(rawSteps)).sorted().first(where: { arguments[$0] != nil && switchState(arguments[$0]!) == nil }) { fail("\(name): \(bad) is 1 or 0, not \"\(arguments[bad]!)\"") }
    // A save panel turns "/" into ":" in the file's name without a word: whoever asked would look for a file that is not there.
    if let step = rawSteps.first(where: { step in (step["do"] as? String) == "fill" && (step["in_dialog"] as? Bool) == true && arguments.contains { ($0.value.contains("/") || $0.value.contains(":")) && (step["to"] as? String)?.contains("{{\($0.key)}}") == true } }) {
        fail("\(name): a file name cannot hold / or : (\((step["to"] as? String) ?? ""))")
    }
    // A row that ends in "…" asks for more in a window of its own: it is no value to choose, though the pop-up shows it for a moment.
    if let step = rawSteps.first(where: { step in (step["do"] as? String) == "choose" && arguments.contains { $0.value.hasSuffix("…") && (step["to"] as? String) == "{{\($0.key)}}" } }) {
        fail("\(name): the row \((step["to"] as? String).flatMap { arguments[String($0.dropFirst(2).dropLast(2))] } ?? "") opens a window and is no value")
    }
    // "check": ["from_bar < to_bar", "first <= last"]: what must hold between two whole-number arguments.
    for rule in recipe["check"] as? [String] ?? [] {
        let words = rule.split(separator: " ").map(String.init)
        guard words.count == 3, ["<", "<="].contains(words[1]) else { fail("\(name): \"check\" reads \"A < B\" or \"A <= B\", not \"\(rule)\"") }
        guard let a = Int(arguments[words[0]] ?? words[0]), let b = Int(arguments[words[2]] ?? words[2]) else { fail("\(name): \(words[0]) and \(words[2]) are whole numbers") }
        if !(words[1] == "<" ? a < b : a <= b) { let shown = [words[0], words[2]].map { arguments[$0] == nil ? $0 : "\($0) (\(arguments[$0]!))" }
            fail("\(name): \(shown[0]) must be \(words[1] == "<" ? "less than" : "at most") \(shown[1])") }
    }
    // An argument that can only be one of a few words: a wrong one would be found out at Logic's own question, halfway.
    let same = { (text: String) in text.lowercased().replacingOccurrences(of: "’", with: "'") }
    for (key, allowed) in (recipe["choices"] as? [String: [String]] ?? [:]).sorted(by: { $0.key < $1.key }) {
        if let given = arguments[key], !allowed.map(same).contains(same(given)) { fail("\(name): \(key) is \(allowed.dropLast().joined(separator: ", ")) or \(allowed.last ?? ""), not \"\(given)\"") }
    }
    if recordRun && !endsInCheck { fail("\(name): --record needs a recipe that ends in a check (\"expect\"): only a check proves it worked") }
    // What running it risks: "reads" leaves everything as it was, "changes" (said when nothing is
    // said) alters the document in a way that can be put back, "final" cannot be taken back (it
    // deletes, sends, or closes without saving) and runs only with --allow-final.
    let risk = (recipe["risk"] as? String) ?? "changes"
    if !["reads", "changes", "final"].contains(risk) { fail("\(name): \"risk\" is reads, changes or final, not \"\(risk)\"") }
    if !run.dry {
        if risk == "final" && !allowFinal { fail("\(name) cannot be taken back (its risk is final). Run it with --allow-final.") }
        if verified.isEmpty && !firstRun && !verifiedVersions(recipe, [:]).isEmpty { fail("\(name) was proven before a block it uses was changed (\(whole.marks.keys.sorted().joined(separator: ", "))). Run it with --first-run, watching \(appName).") }
        if verified.isEmpty && !firstRun { fail("\(name) has never been seen to work. Run it with --first-run, watching \(appName).") }
        if !verified.isEmpty && !verified.contains(version) && !firstRun { fail("\(name) was verified on \(appName) \(verified.joined(separator: ", ")); this is \(version). Run it with --first-run, watching \(appName).") }
    }
    // Some things Logic only does as the app in front (its Track menu is greyed otherwise). The
    // tool never brings Logic forward itself: a recipe that needs it says so and stops if it is not.
    if (recipe["needs_front"] as? Bool) == true && !run.dry && !logic().app.isActive {
        fail("\(name) needs \(appName) in front (its menus are greyed otherwise). Bring \(appName) forward and run it again.")
    }
    // A settings window opens on the ordinary desktop: from a project in full screen the Mac goes there, and the
    // project's own window can then not be read, so the recipe could not finish and would leave the settings open.
    if (recipe["not_full_screen"] as? Bool) == true && !run.dry,
       windowsOfLogic().contains(where: { (attribute($0.element, "AXFullScreen") as? Bool) == true }) {
        fail("\(name) cannot be done while \(appName) is in full screen: the window it opens is on another desktop. Leave full screen and run it again.")
    }
    if onlyCheck { return 0 }
    // A recipe made of others: the whole tree is worked out, and every recipe in it checked, before anything is done.
    if madeOfOthers(rawSteps) {
        do {
            _ = try outline(rawSteps, arguments, of: file, inside: [URL(fileURLWithPath: file).deletingPathExtension().lastPathComponent]) { inner, given in
                _ = runRecipe(inner, given, run, firstRun: firstRun, allowFinal: allowFinal, onlyCheck: true)
            }
        } catch { fail("\(name): \((error as? Trouble)?.message ?? "\(error)"). Nothing was done.") }
    }
    let os = ProcessInfo.processInfo.operatingSystemVersion
    say("\(name)\(run.dry ? " (dry: nothing is done)" : "")  —  \(appName) \(version), verified on \(verified.isEmpty ? "nothing yet" : verified.joined(separator: ", ")), \(risk)\(own)")
    if reportFile != nil { reportLines.append("    recipe file \((file as NSString).lastPathComponent), AbleHands \(toolVersion), macOS \(os.majorVersion).\(os.minorVersion).\(os.patchVersion), \(ISO8601DateFormatter().string(from: Date()))" + (arguments.isEmpty ? "" : ", arguments: " + arguments.keys.sorted().joined(separator: ", "))) }
    let started = Date()
    /// Does the steps in turn; false when one failed and the recipe is to stop.
    func go(_ steps: [[String: Any]], _ arguments: [String: String], top: Int?, _ prefix: String) -> Bool {
        for (index, raw) in steps.enumerated() {
            let from = top == nil ? whole.from[index] : (step: top!, block: nil)
            let label = prefix + "\(index + 1)/\(steps.count)" + (from.block.map { "  [\($0)]" } ?? "")
            do {
                switch raw["do"] as? String {
                case "run":
                    let it = try called(raw, arguments, from: file)
                    say("  \(label)  run \(it.name)")
                    sayDepth += 1; defer { sayDepth -= 1 }
                    if runRecipe(it.file, withOwnValues(it.arguments, for: it.file, run), run, firstRun: firstRun, allowFinal: allowFinal) != 0 { throw Trouble(message: "the recipe \(it.name) stopped") }
                    continue
                case "each":
                    let items = try itemsOf(raw, arguments)
                    for (n, item) in items.enumerated() {
                        say("  \(label)  \(n + 1) of \(items.count): \(shownItem(item))")
                        if !go(raw["steps"] as? [[String: Any]] ?? [], arguments.merging(item) { $1 }, top: from.step, label + " · ") { return false }
                    }
                    continue
                default: break
                }
                // swiftlint:disable:next force_cast
                let step = try fill(raw, arguments) as! [String: Any]
                let stepStarted = Date()
                inRecipe = true; defer { inRecipe = false }
                let said = try runStep(step, run)
                say("  \(label)  " + said + (debugging ? "   [\(Int(Date().timeIntervalSince(stepStarted) * 1000)) ms]" : ""))
            } catch {
                let trouble = error as? Trouble ?? Trouble(message: "\(error)")
                if run.dry {
                    say("  \(label)  not findable now (it may only appear after earlier steps): \(trouble.message)")
                    continue
                }
                say("  \(label)  FAILED: \(trouble.message)")
                if let note = raw["note"] as? String { say("        the step was meant to: \(note)") }
                log("recipe \(name) FAILED at step \(index + 1): \(trouble.message)")
                tidyUp(recipe, failedAt: from.step, arguments, run)
                if sayDepth == 0, !trouble.message.contains("shows a "), let now = refusal(project: run.project, inDialog: false), now.contains("shows a ") {
                    say("        \(now) now: it may be asking something. Answer it before anything else is run.")
                }
                say("stopped at step \(top == nil ? "\(index + 1)" : label)\(whole.marks.isEmpty && top == nil ? "" : " (step \(from.step) of the recipe's own file\(from.block.map { ", in the block \($0)" } ?? ""))"). Nothing after it was done. This is where to look again.")
                return false
            }
        }
        return true
    }
    if !go(rawSteps, arguments, top: nil, "") { writeReport(); return 2 }
    let seconds = String(format: "%.2f", Date().timeIntervalSince(started))
    say(run.dry ? "dry run over in \(seconds) s" : "done in \(seconds) s")
    if !run.dry {
        log("recipe \(name) done in \(seconds) s")
        if recordRun {
            let said = verified.contains(version) ? "already recorded as verified on \(appName) \(version)" : record(file, version, whole.marks)
            say(said); log("recipe \(name): " + said)
        }
    }
    writeReport()
    return 0
}

let messagingApps: Set<String> = ["net.whatsapp.WhatsApp", "com.apple.mail", "com.apple.MobileSMS", "com.tinyspeck.slackmacgap",
                                   "org.whispersystems.signal-desktop", "ru.keepcoder.Telegram", "com.hnc.Discord"]
let keyCodes: [String: (code: CGKeyCode, flags: CGEventFlags)] = [
    "escape": (53, []), "return": (36, []), "tab": (48, []), "delete": (51, []), "select-all": (0, .maskCommand)]

/// The "type" and "key" steps. Letters typed anywhere but a text field are an app's shortcuts, so all but Escape
/// need a text field to have the keyboard, and it must be the one the step names (or be inside it).
func sendKeys(_ verb: String, _ step: [String: Any], _ find: Find, _ run: Run) throws -> String {
    let wanted = step["key"] as? String, words = step["text"] as? String
    if verb == "key", wanted.flatMap({ keyCodes[$0] }) == nil { throw Trouble(message: "key is one of \(keyCodes.keys.sorted().joined(separator: ", "))") }
    if verb == "type" {
        guard let words, !words.isEmpty, words.count <= 500 else { throw Trouble(message: "type needs \"text\" of 1 to 500 characters") }
        if words.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) || CharacterSet.newlines.contains($0) }) {
            throw Trouble(message: "type takes no line breaks or control characters")
        }
    }
    if wanted == "return" {
        if messagingApps.contains(targetBundleID) { throw Trouble(message: "Return is never sent to \(appName): it sends messages") }
        if dialogOnly { throw Trouble(message: "Return is never sent to a dialog: press its button by name") }
    }
    let found = try resolve(find)
    if run.dry { return "would send \(wanted ?? "the text") to \(oneLine(found))" }
    let (app, root) = logic()
    let textRoles = [kAXTextFieldRole as String, kAXTextAreaRole as String, kAXComboBoxRole as String]
    let openMenu = wanted == "escape" && (attribute(found.element, kAXRoleAttribute) as? String) == (kAXMenuItemRole as String)
    func landing() throws -> AXUIElement? {       // where a key would land now; throws unless that is allowed
        if IsSecureEventInputEnabled() { throw Trouble(message: "a password field or prompt has secure input on; no key was sent") }
        guard app.isActive else { throw Trouble(message: "keys are sent only with \(appName) in front") }
        if openMenu { return nil }
        guard let raw = attribute(root, kAXFocusedUIElementAttribute), CFGetTypeID(raw) == AXUIElementGetTypeID() else {
            throw Trouble(message: "\(appName) says nothing has the keyboard; no key was sent")
        }
        // swiftlint:disable:next force_cast
        let focused = raw as! AXUIElement
        if (attribute(focused, kAXSubroleAttribute) as? String) == (kAXSecureTextFieldSubrole as String) { throw Trouble(message: "that is a password field; no key was sent") }
        if wanted != "escape", !textRoles.contains((attribute(focused, kAXRoleAttribute) as? String) ?? "") {
            throw Trouble(message: "no text field has the keyboard (keys elsewhere are shortcuts); no key was sent")
        }
        var walker = focused
        for _ in 0..<6 {
            if CFEqual(walker, found.element) { return focused }
            guard let up = attribute(walker, kAXParentAttribute), CFGetTypeID(up) == AXUIElementGetTypeID() else { break }
            // swiftlint:disable:next force_cast
            walker = up as! AXUIElement
        }
        throw Trouble(message: "the keyboard is not in \(find.words); no key was sent")
    }
    _ = waitFor(2) { (try? landing()) != nil }
    _ = try landing()
    let source = CGEventSource(stateID: .hidSystemState), pid = app.processIdentifier
    func send(_ code: CGKeyCode, _ flags: CGEventFlags, _ units: [UniChar]) throws {
        for down in [true, false] {
            guard let event = CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: down) else { throw Trouble(message: "the key could not be made") }
            event.flags = flags                  // nothing the user happens to be holding comes along
            if !units.isEmpty { event.keyboardSetUnicodeString(stringLength: units.count, unicodeString: units) }
            event.postToPid(pid)
            usleep(15_000)
        }
    }
    if let words {
        for character in words {
            _ = try landing()                    // the keyboard may move while typing
            try send(0, [], Array(String(character).utf16))
        }
        log("did  type  \"\(words.prefix(80))\"\(words.count > 80 ? "…" : "") (\(words.count) characters, to \(appName) only)  \(oneLine(found))")
        usleep(150_000); forgetReading()
        return "typed \(words.count) characters into \(find.words)"
    }
    let key = keyCodes[wanted!]!
    try send(key.code, key.flags, [])
    log("did  key  \(wanted!) (to \(appName) only)  \(oneLine(found))")
    usleep(150_000); forgetReading()
    return "sent \(wanted!) to \(find.words)"
}

/// A find that names exactly this control, for whoever writes a recipe: the identifier if the app
/// gave it one, else the name, then the nearest place around it that makes it the only one.
func findFor(_ arguments: [String]) -> Never {
    guard let path = arguments.first(where: { !$0.hasPrefix("--") }) else { fail("find-for needs a path from `hands see`, like w0/3/1") }
    let (_, root) = logic()
    let wanted = element(at: path, root: root)
    anyWindow = true
    func identifier(_ element: AXUIElement) -> String? { (attribute(element, kAXIdentifierAttribute) as? String).flatMap { $0.isEmpty ? nil : $0 } }
    func spec(_ element: AXUIElement, name: Bool, id: Bool) -> [(String, String)]? {
        let (kind, itsName, _) = describe(element)
        var out = [("kind", kind)]
        if name { guard let itsName, !itsName.isEmpty else { return nil }; out.append(("name", itsName)) }
        if id { guard let itsID = identifier(element) else { return nil }; out.append(("id", itsID)) }
        return out
    }
    func json(_ pairs: [(String, String)]) -> String {
        "{" + pairs.map { "\"\($0.0)\": " + (String(data: (try? JSONSerialization.data(withJSONObject: [$0.1], options: [.withoutEscapingSlashes])) ?? Data(), encoding: .utf8) ?? "[\"\"]").dropFirst().dropLast() }.joined(separator: ", ") + "}"
    }
    func only(_ own: [(String, String)], in scope: [(String, String)]?) -> Bool {
        var raw: [String: Any] = Dictionary(uniqueKeysWithValues: own.map { ($0.0, $0.1 as Any) })
        if let scope { raw["in"] = [Dictionary(uniqueKeysWithValues: scope.map { ($0.0, $0.1 as Any) })] }
        guard let find = try? Find(raw), let hit = try? resolve(find) else { return false }
        return CFEqual(hit.element, wanted)
    }
    func show(_ own: [(String, String)], _ scope: [(String, String)]?, nth: Int? = nil) -> Never {
        var text = json(own)
        if let nth { text = String(text.dropLast()) + ", \"nth\": \(nth)}" }
        if let scope { text = String(text.dropLast()) + ", \"in\": [" + json(scope) + "]}" }
        print(oneLine((path, wanted)) + (identifier(wanted).map { " #\($0)" } ?? ""))
        print("find:   " + text)
        func quoted(_ word: String) -> String { word.contains(" ") || word.isEmpty ? "\"\(word)\"" : word }
        var flags = own.map { "--\($0.0) \(quoted($0.1))" }.joined(separator: " ")
        if let nth { flags += " --nth \(nth)" }
        if let scope {
            if let itsName = scope.first(where: { $0.0 == "name" })?.1, scope.count == 2 { flags = "--in \(quoted(scope[0].1 + ":" + itsName)) " + flags }
            else { flags += "   (the place has no flag form: use the find in a recipe)" }
        }
        print("flags:  " + flags)
        exit(0)
    }
    let own = [spec(wanted, name: false, id: true), spec(wanted, name: true, id: true), spec(wanted, name: true, id: false)].compactMap { $0 }
    for candidate in own where only(candidate, in: nil) { show(candidate, nil) }
    // Not the only one of its kind and name: the nearest place around it that makes it so.
    var parts = path.split(separator: "/").map(String.init)
    var places: [[(String, String)]] = []
    while parts.count > 2 && places.count < 6 {
        parts.removeLast()
        let around = element(at: parts.joined(separator: "/"), root: root)
        if let place = spec(around, name: false, id: true) ?? spec(around, name: true, id: false) { places.append(place) }
    }
    let plain = own + [spec(wanted, name: false, id: false)].compactMap { $0 }
    for place in places { for candidate in plain where only(candidate, in: place) { show(candidate, place) } }
    // Still several alike: its number among them, top to bottom, then left to right.
    if let candidate = own.last ?? plain.last, let find = try? Find(Dictionary(uniqueKeysWithValues: candidate.map { ($0.0, $0.1 as Any) })) {
        let alike = search(windowsRead(), find).compactMap { node in frame(node.element).map { (node, $0) } }.sorted { ($0.1.minY, $0.1.minX) < ($1.1.minY, $1.1.minX) }
        if let at = alike.firstIndex(where: { CFEqual($0.0.element, wanted) }) {
            print("\(alike.count) controls are alike and no place around this one tells them apart: it is number \(at + 1) from the top.")
            show(candidate, nil, nth: at + 1)
        }
    }
    fail("no find names \(oneLine((path, wanted))) alone. Look at what is around it with `hands see --under \(parts.joined(separator: "/"))`.")
}

// MARK: - Command line

func command(_ verb: String, _ arguments: [String]) -> Never {
    var run = Run()
    var find: [String: Any] = [:]
    var scopes: [[String: Any]] = []
    var step: [String: Any] = ["do": verb]
    var recipeArguments: [String: String] = [:]
    var firstRun = false
    var allowFinal = false
    var eachTrack = false
    var bare: [String] = []
    var index = 0
    func next() -> String {
        index += 1
        guard index < arguments.count else { fail("\(arguments[index - 1]) needs a value") }
        return arguments[index]
    }
    while index < arguments.count {
        switch arguments[index] {
        case "--project": run.project = next()
        case "--dry": run.dry = true
        case "--first-run": firstRun = true
        case "--allow-final": allowFinal = true
        case "--record": recordRun = true
        case "--report": reportFile = next()
        case "--each-track": eachTrack = true
        case "--kind": find["kind"] = next()
        case "--name": find["name"] = next()
        case "--name-has": find["name_has"] = next()
        case "--id": find["id"] = next()
        case "--value": find["value"] = next()
        case "--nth": find["nth"] = next()
        case "--in":
            let parts = next().split(separator: ":", maxSplits: 1, omittingEmptySubsequences: false).map(String.init)
            var scope: [String: Any] = [:]
            if let kind = parts.first, !kind.isEmpty { scope["kind"] = kind }
            if parts.count > 1, !parts[1].isEmpty { scope["name"] = parts[1] }
            scopes.append(scope)
        case "--to": step["to"] = next()
        case "--is": step["is"] = next()
        case "--was": step["was"] = next()
        case "--values": step["values"] = next().components(separatedBy: "|")
        case "--confirm": step["confirm"] = true
        case "--number": step["number"] = next()
        case "--gone": step["gone"] = true
        case "--too": step["too"] = true
        case "--keyboard": step["keyboard"] = true
        case "--in-dialog": step["in_dialog"] = true
        case "--any-window": step["any_window"] = true
        case "--no-project": step["no_project"] = true
        case "--even-greyed": step["even_greyed"] = true
        case "--timeout": step["timeout"] = NSNumber(value: Double(next()) ?? 4)
        case "--depth": step["depth"] = NSNumber(value: Int(next()) ?? 8)
        case "--arg":
            let parts = next().split(separator: "=", maxSplits: 1).map(String.init)
            guard parts.count == 2 else { fail("--arg wants key=value") }
            recipeArguments[parts[0]] = parts[1]
        default:
            if arguments[index].hasPrefix("--") { fail("unknown option \(arguments[index])") }
            bare.append(arguments[index])
        }
        index += 1
    }
    if verb == "run" {
        guard let file = bare.first else { fail("run needs a recipe file") }
        if eachTrack {
            // The recipe once for every track in the Tracks header, with track = its name, in one go.
            var names: [String] = []
            projectText = run.project
            let header = searchNearest(windowsRead(), try! Find(["kind": "Group", "name": "Tracks header"]))
            for item in header.flatMap({ search([$0], try! Find(["kind": "LayoutItem", "name_has": "Track "])) }) {
                guard let name = item.name, name.hasPrefix("Track "), let open = name.firstIndex(of: "“"), name.hasSuffix("”") else { continue }
                names.append(String(name[name.index(after: open)...].dropLast()))
            }
            guard !names.isEmpty else { fail("no tracks were found in the Tracks header") }
            var worst: Int32 = 0
            for name in names {
                print("track: \(name)")
                recipeArguments["track"] = name
                worst = max(worst, runRecipe(file, withOwnValues(recipeArguments, for: file, run), run, firstRun: firstRun, allowFinal: allowFinal))
            }
            exit(worst)
        }
        exit(runRecipe(file, withOwnValues(recipeArguments, for: file, run), run, firstRun: firstRun, allowFinal: allowFinal))
    }
    if verb == "menu" {
        guard let row = bare.first else { fail("menu needs a row, like \"View > Show Browser\"") }
        step["row"] = row
    } else if verb != "fill" {
        if !scopes.isEmpty { find["in"] = scopes }
        step["find"] = find
    }
    do {
        print(try runStep(step, run))
        exit(0)
    } catch let trouble as Trouble {
        fail(trouble.message)
    } catch {
        fail("\(error)")
    }
}

if ProcessInfo.processInfo.environment["HANDS_OWN_PERMISSION"] == "1" { startAgainOnOwnPermission() }
var arguments = Array(CommandLine.arguments.dropFirst())
// --app BUNDLE_ID anywhere on the line picks the app to touch (default: Logic Pro, or HANDS_APP).
if let at = arguments.firstIndex(of: "--app") {
    guard at + 1 < arguments.count else { fail("--app needs a bundle identifier, such as com.apple.TextEdit") }
    target(arguments[at + 1]); arguments.removeSubrange(at...(at + 1))
}
switch arguments.first {
case "see": see(parse(Array(arguments.dropFirst())))
case "menus": menus(Array(arguments.dropFirst()))
case "where": whereIsLogic()
case "steps":
    guard let file = arguments.dropFirst().first else { fail("steps needs a recipe file") }
    showSteps(file)
case "plan": showPlan(Array(arguments.dropFirst()))
case "find-for": findFor(Array(arguments.dropFirst()))
case "doctor":
    // What stands between this Mac and a working tool: the script beside bin/ says it (it also runs unbuilt).
    let script = URL(fileURLWithPath: Bundle.main.executablePath ?? CommandLine.arguments[0]).resolvingSymlinksInPath()
        .deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("doctor")
    let check = Process(); check.executableURL = script
    do { try check.run() } catch { fail("the doctor script is not at \(script.path)") }
    check.waitUntilExit(); exit(check.terminationStatus)
case "says":
    // What the tool makes of a knob's words ("1.2 kHz"): its number in the smaller unit. Needs no app; for checks/units.py.
    print(saidNumber(arguments.dropFirst().joined(separator: " ")).map { "\($0.number * unitSize($0.unit)) \(unitFamily($0.unit))" } ?? "words")
case "read-file":
    // Reads the rows of a saved picture (optionally only a part: x y width height in pixels). For tuning the reader offline.
    let rest = Array(arguments.dropFirst())
    guard let file = rest.first, let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: file) as CFURL, nil),
          var picture = CGImageSourceCreateImageAtIndex(source, 0, nil) else { fail("read-file needs a picture") }
    let numbers = rest.dropFirst().compactMap { Int($0) }
    if numbers.count == 4, let part = picture.cropping(to: CGRect(x: numbers[0], y: numbers[1], width: numbers[2], height: numbers[3])) { picture = part }
    do {
        let rows = try readRows(picture, bounds: CGRect(x: 0, y: 0, width: picture.width, height: picture.height))
        for row in rows { print("\(Int(row.point.x)),\(Int(row.point.y))  \(row.text)") }
    } catch { fail("\(error)") }
case "read-selftest":
    // Draws a menu-like column of rows and reads it back: checks the text reading with no Logic and no capture.
    let wanted = ["All", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "IAC Driver Bus 1", "Virtual MIDI Port"]
    let size = CGSize(width: 212, height: CGFloat(wanted.count) * 22 + 8)
    let image = NSImage(size: size, flipped: true) { _ in
        NSColor(white: 0.16, alpha: 1).setFill()
        NSRect(origin: .zero, size: size).fill()
        for (index, row) in wanted.enumerated() {
            (row as NSString).draw(at: NSPoint(x: 22, y: 4 + CGFloat(index) * 22 + 3), withAttributes: [.font: NSFont.menuFont(ofSize: 13), .foregroundColor: NSColor.white])
        }
        return true
    }
    guard let drawn = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width) * 2, pixelsHigh: Int(size.height) * 2, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { fail("no canvas") }
    drawn.size = size
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: drawn)
    image.draw(in: NSRect(origin: .zero, size: size))
    NSGraphicsContext.restoreGraphicsState()
    guard let picture = drawn.cgImage else { fail("no picture") }
    do {
        let started = Date()
        let rows = try readRows(picture, bounds: CGRect(origin: .zero, size: size))
        var right = 0
        for (index, row) in wanted.enumerated() {
            let expectedY = 4 + CGFloat(index) * 22 + 11
            let hits = rows.filter { $0.text == row }
            let ok = hits.count == 1 && abs(hits[0].point.y - expectedY) < 6
            if ok { right += 1 } else { print("  wrong: \"\(row)\" -> \(hits.map { "y=\(Int($0.point.y))" }) (expected y=\(Int(expectedY)))") }
        }
        print("read \(rows.count) rows in \(String(format: "%.2f", Date().timeIntervalSince(started))) s: \(rows.map(\.text).joined(separator: " | "))")
        print("\(right) of \(wanted.count) rows read exactly and in place")
    } catch { fail("\(error)") }
case "show", "hide":      // the whole app, as Cmd+H does; showing leaves it behind whatever is in front
    let rest = Array(arguments.dropFirst())
    if let at = rest.firstIndex(of: "--app"), at + 1 < rest.count { target(rest[at + 1]) }
    if lookOnly() { fail("refused: look-only is on") }
    let app = logic().app, hide = arguments.first == "hide"
    if app.isHidden == hide { print("\(appName) was already \(hide ? "hidden" : "showing")"); exit(0) }
    // Hidden while it shows a dialog, Live never closes that window (seen twice on 2026-12-27, during a pack's install and the rescan after it).
    if hide, windowsOfLogic().contains(where: { [kAXDialogSubrole as String, kAXSystemDialogSubrole as String].contains((attribute($0.element, kAXSubroleAttribute) as? String) ?? "") }) {
        fail("refused: \(appName) shows a dialog, which hiding could leave standing for good")
    }
    if hide { app.hide() } else { app.unhide() }
    guard waitFor(3, { RunLoop.current.run(until: Date().addingTimeInterval(0.02)); return app.isHidden == hide }) else { fail("\(appName) could not be \(hide ? "hidden" : "shown")") }
    log("did  \(hide ? "hide" : "show")  \(appName)")
    print("\(appName) is \(hide ? "hidden" : "showing, behind")")
case let verb? where ["press", "ensure", "set", "pick", "menu", "read", "wait", "expect", "look", "attrs", "select", "choose", "choose-path", "rows", "raise", "close", "fill", "click", "unfold", "fold", "showmenu", "open", "download-pack", "run"].contains(verb):
    command(verb, Array(arguments.dropFirst()))
default:
    print("""
    hands where | see | menus                         look (see the top of hands.swift)
    hands doctor                                      what stands between this Mac and a working tool
    hands steps RECIPE.json                           a recipe's steps in full, its shared blocks put in
    hands plan RECIPE.json [--arg key=value]...       everything a recipe would do, the recipes inside it too
    hands find-for PATH                               a find that names exactly that control
    hands press|ensure|set|pick|read|wait|look FIND   one control, found by kind and name
    hands menu "View > Show Browser"
    hands run RECIPE.json [--arg key=value]... [--first-run] [--allow-final] [--record] [--report FILE]
    acting needs --project TEXT; --dry does nothing and says what it would do
    """)
}
