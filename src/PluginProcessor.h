/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (LUFTGITARRE) */
#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include <atomic>
#include "Strokes.h"
#include "guard.h"
#include "SwtdMidiLearn.h"
#include "MpeEar.h"
#include "SwtdTuning.h"

namespace lgp {
enum Param { ART, PICKUP, VOL, TONE, MUTE, FRET, NOISE, VIB, HUMAN, SWING, COMP, DRIVE, GAIN, BASS, MID, TREBLE, CHORUS, DELAY, HALL, PATTERN, SLOT, S1, S2, S3, S4, SHAPE, SPEED, TWICE, SOLO, MPE, SPREAD, SLIDE, LOWKEYS, HOLD, NPARAM };
juce::String shownAs(int param, float value);
inline bool ofTheSound(int p) { return p != VOL && p != MPE && p != SLIDE && p != LOWKEYS && p != HOLD; }
inline bool isChoice(int p) { return p <= PICKUP || p >= PATTERN; }
struct Def { const char *id, *name; float lo, hi, def; };
inline const Def DEF[NPARAM] = {
    { "art", "PLAYING", 0, 4, 0 }, { "pickup", "PICKUP", 0, 4, 2 }, { "vol", "VOLUME", -30, 12, 0 }, { "tone", "TONE", 0, 1, 1 }, { "mute", "MUTE", 0, 1, .5f },
    { "fret", "FRET", 0, 12, 5 }, { "noise", "NOISE", 0, 1, .5f }, { "vib", "VIBRATO", 0, 1, 0 }, { "human", "HUMAN", 0, 1, .5f }, { "swing", "SWING", 0, 1, 0 },
    { "comp", "SQUEEZE", 0, 1, 0 }, { "drive", "DRIVE", 0, 1, 0 }, { "gain", "GAIN", 0, 1, .2f }, { "bass", "BASS", 0, 1, .5f }, { "mid", "MIDDLE", 0, 1, .5f }, { "treble", "TREBLE", 0, 1, .5f },
    { "chorus", "CHORUS", 0, 1, 0 }, { "delay", "DELAY", 0, 1, 0 }, { "hall", "HALL", 0, 1, .2f },
    { "pattern", "PATTERN", 0, 1, 0 }, { "slot", "PATTERN KEY", 0, 3, 0 }, { "slot1", "PATTERN 1", 0, lg::NPAT - 1, 0 }, { "slot2", "PATTERN 2", 0, lg::NPAT - 1, 1 }, { "slot3", "PATTERN 3", 0, lg::NPAT - 1, 3 }, { "slot4", "PATTERN 4", 0, lg::NPAT - 1, 6 },
    { "shape", "ONE KEY", 0, lg::NSHAPE - 1, 0 }, { "speed", "SPEED", 0, 2, 1 }, { "double", "DOUBLE", 0, 1, 0 }, { "solo", "SOLO", 0, 1, 0 }, { "mpe", "MPE", 0, 1, 0 }, { "spread", "SPREAD", 0, 1, 0 }, { "slide", "SLIDE", 0, 1, 0 }, { "lowkeys", "LOW KEYS", 0, 1, 1 }, { "hold", "HOLD", 0, 1, 0 } };
struct Set { int p; float v; };
struct Preset { const char *name; std::vector<Set> set; };
inline const std::vector<Preset> &presets()
{
    static const std::vector<Preset> p {
        { "INIT", {} },
        { "MIDNIGHT TOLL", { { PATTERN, 1 }, { SHAPE, 3 }, { S1, 0 }, { S2, 12 }, { S3, 2 }, { S4, 15 }, { MUTE, .54f }, { COMP, .34f }, { CHORUS, .36f }, { DELAY, .34f }, { HALL, .34f }, { TREBLE, .54f } } },
        { "GLASS HOTEL", { { PICKUP, 0 }, { NOISE, .35f }, { COMP, .42f }, { CHORUS, .62f }, { DELAY, .42f }, { HALL, .62f }, { VIB, .16f }, { S1, 1 }, { S2, 10 }, { S3, 14 }, { S4, 6 }, { TREBLE, .52f } } },
        { "OPEN ROAD", { { COMP, .34f }, { DRIVE, .28f }, { GAIN, .30f }, { BASS, .47f }, { TREBLE, .53f }, { CHORUS, .36f }, { DELAY, .32f }, { HALL, .34f }, { S1, 0 }, { S2, 12 }, { S3, 2 }, { S4, 15 } } } };
    return p;
}
}
class GuitarProcessor : public juce::AudioProcessor, public swtd::MidiLearnHost
{
public:
    swtd::MidiLearn midiLearn;
    swtd::MidiLearn &getMidiLearn() override { return midiLearn; }
    GuitarProcessor();
    ~GuitarProcessor() override { apvts.removeParameterListener("mpe", &ear); }
    void prepareToPlay(double, int) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported(const BusesLayout &) const override;
    void processBlock(juce::AudioBuffer<float> &, juce::MidiBuffer &) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorEditor *createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return "LUFTGITARRE"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    bool supportsMPE() const override { return true; }
    double getTailLengthSeconds() const override { return 8.0; }
    int getNumPrograms() override { return (int)lgp::presets().size(); }
    int getCurrentProgram() override { return program; }
    void setCurrentProgram(int) override;
    const juce::String getProgramName(int i) override { return i >= 0 && i < getNumPrograms() ? lgp::presets()[(size_t)i].name : ""; }
    void changeProgramName(int, const juce::String &) override {}
    void getStateInformation(juce::MemoryBlock &) override;
    void setStateInformation(const void *, int) override;
    juce::RangedAudioParameter *param(int p) const { return params[p]; }
    float value(int p) const { return raw[p]->load(); }
    int choice(int p) const { return juce::roundToInt(value(p)); }
    /* a way of playing or a pattern, clicked: also when a low key has switched away from what the parameter says */
    /* what the hand is set to, by a button, by the host or by a low key that was tapped (the parameter knows nothing of the keys) */
    int hand() const { const int a = artAsk.load(); return a >= 0 ? a : artWas != choice(lgp::ART) ? choice(lgp::ART) : band->lampBase.load(); }
    void ask(int art) { artAsk = art; } void askSlot(int s) { slotAsk = s; }
    void fromPanel(const juce::MidiMessage &m) { const juce::SpinLock::ScopedLockType l(clickLock); clicks.addEvent(m, 0); }      /* a low key, clicked */
    bool loaded() const { return strokes->ready(); }
    swtd::MpeEar ear; bool mpe() const { return value(lgp::MPE) > .5f || ear.found; }      /* the lamp, or an MPE keyboard that was noticed */
    juce::String userName() const { const juce::ScopedLock l(nameLock); return user; }
    void setUserName(const juce::String &n) { const juce::ScopedLock l(nameLock); user = n; }
    float passed() const { return guard.g; }      /* what the guard lets through, 1: everything */
    std::unique_ptr<lg::Band> band; std::atomic<int> lowKeys { 0 };      /* the low keys that are down, for the picture */
    juce::SharedResourcePointer<Strokes> strokes;
    double uiScale = 0.0;
    std::atomic<int> program { 0 };
    juce::AudioProcessorValueTreeState apvts;
private:
public:
    swtd::Tuning tuning;                                                /* M1CR0 or another MTS-ESP master sets the scale */
private:
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    void handle(const juce::MidiMessage &); void mpeFound(); void more(); void controls();
    bool made = false; ss::Guard guard; std::atomic<int> artWas { -1 }; int slotWas = -1, asleep = 1 << 20; std::atomic<int> artAsk { -1 }, slotAsk { -1 };
    /* the guitarists play at 48 kHz; what the host wants is read from their sound with a 32 point filter */
    std::vector<float> ring[2]; juce::int64 wrote = 0; double readAt = 0, stepBy = 1; std::vector<float> sincs; bool same = true; double ppq0 = 0, read0 = 0; bool rolling = false; double bpm = 120;
    juce::SpinLock clickLock; juce::MidiBuffer clicks, clicked; float vol = 1; juce::RangedAudioParameter *params[lgp::NPARAM] {}; std::atomic<float> *raw[lgp::NPARAM] {};
    juce::CriticalSection nameLock; juce::String user;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(GuitarProcessor)
};
