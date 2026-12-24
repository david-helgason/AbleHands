import CoreMIDI
import Foundation
// mcu: poses as a Mackie Control on a virtual MIDI port pair called "AbleHands MCU".
// NOT YET TESTED AGAINST LOGIC: it needs a Mackie Control installed by hand in
// Logic Pro > Control Surfaces > Setup… with both its ports set to "AbleHands MCU".
// Seen on Logic 13.0.1: the moment the port appears Logic asks it "which device are you?"
// (sysex F0 00 00 66 <10|11|14|15|17> 00 F7). This tool does NOT answer: a correct answer
// would make Logic install the control surface by itself, which is the user's decision.
//
//   mcu listen [SECONDS]          print what Logic sends (lamps, faders, display text)
//   mcu press NAME [STRIP]        press and release a button, then listen 1 s
//        NAME: rec solo mute select (STRIP 1-8), bank- bank+ channel- channel+,
//              rewind forward stop play record
//   mcu fader STRIP VALUE         move a fader (STRIP 1-8, 9 = master; VALUE 0-16383), listen 1 s
//
// The protocol, for whoever tests this: buttons are note-ons on channel 1 (127 down, 0 up):
// rec 0-7, solo 8-15, mute 16-23, select 24-31, bank 46/47, channel 48/49, rewind 91,
// forward 92, stop 93, play 94, record 95. Faders are pitch bend on channels 1-9, touch
// notes 104-112. Logic answers with the same notes for the lamps, pitch bend for the
// faders, and sysex F0 00 00 66 14 12 <place> <text> F7 for the two display lines.
let name = "AbleHands MCU" as CFString
var client = MIDIClientRef(); MIDIClientCreate("mcu" as CFString, nil, nil, &client)
var out = MIDIEndpointRef(); MIDISourceCreate(client, name, &out)        // we -> Logic
var display = [UInt8](repeating: 32, count: 112)
let lamps: [ClosedRange<UInt8>: String] = [0...7: "rec", 8...15: "solo", 16...23: "mute", 24...31: "select"]
func show(_ bytes: [UInt8]) {
    guard let status = bytes.first else { return }
    if status == 0x90, bytes.count >= 3 {
        let (note, value) = (bytes[1], bytes[2])
        if let (range, what) = lamps.first(where: { $0.key.contains(note) }) {
            print("lamp \(what) \(note - range.lowerBound + 1) \(value == 0 ? "off" : value == 127 ? "on" : "blinking")")
        } else { print("lamp note \(note) =\(value)") }
    } else if status & 0xF0 == 0xE0, bytes.count >= 3 {
        print("fader \((status & 0x0F) + 1) =\(Int(bytes[1]) | Int(bytes[2]) << 7)")
    } else if status == 0xF0, bytes.count > 7, bytes[5] == 0x12 {
        let at = Int(bytes[6]); let text = Array(bytes[7..<(bytes.count - 1)])
        for (i, c) in text.enumerated() where at + i < display.count { display[at + i] = c }
        print("display 1: \(String(bytes: display[0..<56], encoding: .ascii) ?? "")")
        print("display 2: \(String(bytes: display[56..<112], encoding: .ascii) ?? "")")
    } else if status == 0xF0 {
        print("sysex " + bytes.map { String(format: "%02X", $0) }.joined(separator: " "))
    }
}
var dest = MIDIEndpointRef()                                             // Logic -> us
MIDIDestinationCreateWithBlock(client, name, &dest) { list, _ in
    var packet = list.pointee.packet
    for _ in 0..<list.pointee.numPackets {
        let n = Int(packet.length)
        show(withUnsafeBytes(of: &packet.data) { Array($0.prefix(n)) })
        packet = MIDIPacketNext(&packet).pointee
    }
}
func send(_ bytes: [UInt8]) {
    var list = MIDIPacketList(); let p = MIDIPacketListInit(&list)
    _ = MIDIPacketListAdd(&list, 1024, p, mach_absolute_time(), bytes.count, bytes)
    MIDIReceived(out, &list)
}
func listen(_ seconds: Double) { RunLoop.current.run(until: Date().addingTimeInterval(seconds)) }
let args = Array(CommandLine.arguments.dropFirst())
func fail(_ why: String) -> Never { FileHandle.standardError.write((why + "\n").data(using: .utf8)!); exit(2) }
listen(1.5)   // a new port takes a moment to be seen by Logic
switch args.first {
case "listen":
    listen(args.count > 1 ? Double(args[1]) ?? 10 : 10)
case "press":
    guard args.count >= 2 else { fail("press needs a button name") }
    let strip = args.count > 2 ? (Int(args[2]) ?? 0) : 0
    let perStrip: [String: UInt8] = ["rec": 0, "solo": 8, "mute": 16, "select": 24]
    let single: [String: UInt8] = ["bank-": 46, "bank+": 47, "channel-": 48, "channel+": 49, "rewind": 91, "forward": 92, "stop": 93, "play": 94, "record": 95]
    let note: UInt8
    if let base = perStrip[args[1]] {
        guard (1...8).contains(strip) else { fail("\(args[1]) needs a strip from 1 to 8") }
        note = base + UInt8(strip - 1)
    } else if let n = single[args[1]] { note = n } else { fail("no button called \(args[1])") }
    send([0x90, note, 127]); usleep(60_000); send([0x90, note, 0])
    listen(1)
case "fader":
    guard args.count >= 3, let strip = Int(args[1]), (1...9).contains(strip), let value = Int(args[2]), (0...16383).contains(value) else { fail("fader needs a strip from 1 to 9 and a value from 0 to 16383") }
    let touch = UInt8(103 + strip)
    send([0x90, touch, 127])
    send([0xE0 | UInt8(strip - 1), UInt8(value & 0x7F), UInt8(value >> 7)])
    usleep(60_000); send([0x90, touch, 0])
    listen(1)
default:
    fail("mcu listen [SECONDS] | press NAME [STRIP] | fader STRIP VALUE   (see the top of tools/mcu.swift)")
}
