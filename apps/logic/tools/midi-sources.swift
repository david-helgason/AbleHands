import CoreMIDI
// midi-sources   prints the name of every MIDI source on this Mac, one per line.
for i in 0..<MIDIGetNumberOfSources() {
    var n: Unmanaged<CFString>?
    if MIDIObjectGetStringProperty(MIDIGetSource(i), kMIDIPropertyDisplayName, &n) == noErr, let s = n { print(s.takeRetainedValue()) }
}
