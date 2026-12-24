import CoreMIDI
import Foundation
// playnotes FILE.json [WAIT]   plays {"notes": [[start s, pitch, velocity, length s, channel 1-16], ...], "controls": [...] (optional)}
// on a virtual MIDI source named by HANDS_MIDI_PORT (default "AbleHands"; see apps/logic/commands/setting).
var client = MIDIClientRef(); MIDIClientCreate("playnotes" as CFString, nil, nil, &client)
var src = MIDIEndpointRef(); MIDISourceCreate(client, (ProcessInfo.processInfo.environment["HANDS_MIDI_PORT"] ?? "AbleHands") as CFString, &src)
let args = CommandLine.arguments
let data = try! Data(contentsOf: URL(fileURLWithPath: args[1]))
let notes = (try! JSONSerialization.jsonObject(with: data) as! [String: Any])["notes"] as! [[Double]]
var events: [(Double, [UInt8])] = []
for n in notes {
    let ch = UInt8(n[4]) - 1
    events.append((n[0], [0x90 | ch, UInt8(n[1]), UInt8(n[2])]))
    events.append((n[0] + n[3], [0x80 | ch, UInt8(n[1]), 0]))
}
// optional "controls": [[time s, controller, value, channel 1-16], ...]
if let cs = (try! JSONSerialization.jsonObject(with: data) as! [String: Any])["controls"] as? [[Double]] {
    for c in cs { events.append((c[0], [0xB0 | (UInt8(c[3]) - 1), UInt8(c[1]), UInt8(c[2])])) }
}
events.sort { $0.0 < $1.0 || ($0.0 == $1.0 && $0.1[0] < $1.1[0]) }
Thread.sleep(forTimeInterval: args.count > 2 ? Double(args[2])! : 3)
let start = Date()
for (at, bytes) in events {
    let wait = at - Date().timeIntervalSince(start)
    if wait > 0 { Thread.sleep(forTimeInterval: wait) }
    var list = MIDIPacketList(); let p = MIDIPacketListInit(&list)
    _ = MIDIPacketListAdd(&list, 1024, p, mach_absolute_time(), bytes.count, bytes)
    MIDIReceived(src, &list)
}
print("played \(notes.count) notes in \(Int(Date().timeIntervalSince(start))) s")
Thread.sleep(forTimeInterval: 2)
