import CoreMIDI
import Foundation
// chsend WAIT ch:pitch ch:pitch ...   two notes per seat, one second per seat, on the source named by HANDS_MIDI_PORT (default "AbleHands")
var client = MIDIClientRef(); MIDIClientCreate("chsend" as CFString, nil, nil, &client)
var src = MIDIEndpointRef(); MIDISourceCreate(client, (ProcessInfo.processInfo.environment["HANDS_MIDI_PORT"] ?? "AbleHands") as CFString, &src)
let args = CommandLine.arguments
Thread.sleep(forTimeInterval: Double(args[1])!)
func send(_ b: [UInt8]) {
    var list = MIDIPacketList(); let p = MIDIPacketListInit(&list)
    _ = MIDIPacketListAdd(&list, 1024, p, mach_absolute_time(), b.count, b)
    MIDIReceived(src, &list)
}
for a in args.dropFirst(2) {
    let p = a.split(separator: ":"); let ch = UInt8(p[0])! - 1; let n = UInt8(p[1])!
    for _ in 0..<2 { send([0x90 | ch, n, 90]); Thread.sleep(forTimeInterval: 0.4); send([0x80 | ch, n, 0]); Thread.sleep(forTimeInterval: 0.1) }
    print("sent channel \(ch + 1) note \(n)")
}
Thread.sleep(forTimeInterval: 1)
