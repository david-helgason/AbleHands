import CoreMIDI
import Foundation
// mmc play|stop|pause|record|rewind   sends one MIDI Machine Control message to every listener,
// on a virtual MIDI source named by HANDS_MIDI_PORT (default "AbleHands"; see apps/logic/commands/setting).
// Logic obeys only while its project has Project Settings > Synchronization > MIDI >
// "Listen to MIDI Machine Control (MMC) input" on.
let codes: [String: UInt8] = ["stop": 0x01, "play": 0x02, "deferred-play": 0x03, "rewind": 0x05, "record": 0x06, "record-exit": 0x07, "pause": 0x09]
guard CommandLine.arguments.count == 2, let code = codes[CommandLine.arguments[1]] else {
    print("usage: mmc " + codes.keys.sorted().joined(separator: "|")); exit(1)
}
var client = MIDIClientRef(); MIDIClientCreate("mmc" as CFString, nil, nil, &client)
var src = MIDIEndpointRef(); MIDISourceCreate(client, (ProcessInfo.processInfo.environment["HANDS_MIDI_PORT"] ?? "AbleHands") as CFString, &src)
Thread.sleep(forTimeInterval: 1.0)   // a new port is not heard at once
let bytes: [UInt8] = [0xF0, 0x7F, 0x7F, 0x06, code, 0xF7]
var list = MIDIPacketList(); let packet = MIDIPacketListInit(&list)
_ = MIDIPacketListAdd(&list, 1024, packet, mach_absolute_time(), bytes.count, bytes)
MIDIReceived(src, &list)
Thread.sleep(forTimeInterval: 0.5)
