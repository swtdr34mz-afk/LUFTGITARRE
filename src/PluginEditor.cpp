/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (LUFTGITARRE) */
#include "PluginEditor.h"
#include "SwtdGesture.h"
#include "WindowSize.h"
#include "UserPresets.h"
#include "TipsText.h"
#include "ManualText.h"
#include "Places.h"
using namespace lg_ui; using namespace lgp; using juce::Colour;

/* the layout is that of tools/design/scene.py */
namespace {
const Colour MINT(0xff8cffd2), INK(0xffd2ffec), GOLD(0xffdcbc7c), PRINT(0xff4a3320), FOIL(0xffe9d3a2);      /* one light for everything that shines: the sign's */
constexpr int rowK[14] = { FRET, NOISE, VIB, HUMAN, SWING, COMP, DRIVE, GAIN, BASS, MID, TREBLE, CHORUS, DELAY, HALL };
const juce::Rectangle<int> DISPLAY(1239, 671, 222, 42), PREV(1239, 671, 30, 42), NEXT(1431, 671, 30, 42), SAVE(1381, 731, 68, 26), NAME(1269, 671, 162, 42);
struct Group { const char *name; int from, to, row; }; constexpr Group GROUPS[] = { { "HAND", 0, 2, 0 }, { "GROOVE", 3, 4, 0 }, { "PEDALS", 5, 6, 0 }, { "AMP", 0, 3, 1 }, { "SPACE", 4, 6, 1 } };
constexpr float TITLE[2] = { 655, 802 }; constexpr int LAMPX = 1262, LAMPY[5] = { 744, 773, 802, 831, 860 }, HOLDX = 1389; constexpr float FROM = -135, EACH = 15; constexpr int GEMS = 19;
juce::Point<float> pt(places::At a) { return { a.x, a.y }; }
const juce::StringArray OCT { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" };
juce::String keyName(int n) { return OCT[n % 12] + juce::String(n / 12 - 2); }
void glowText(juce::Graphics &g, const juce::String &t, juce::Rectangle<float> r, juce::Colour c, float a = 1) { for (int i = 0; i < 8; i++) { const float q = (float)i * juce::MathConstants<float>::pi / 4; g.setColour(MINT.withAlpha(0.06f * a)); g.drawText(t, r.translated(2.2f * std::cos(q), 2.2f * std::sin(q)), juce::Justification::centred, false); } g.setColour(c.withMultipliedAlpha(a)); g.drawText(t, r, juce::Justification::centred, false); }
}

Control::Control(Panel &p, int pr, float size, int i) : param(pr), k(size), at(i), panel(p) { setMouseCursor(juce::MouseCursor::UpDownResizeCursor); setTitle(DEF[pr].name); }
bool Control::hitTest(int x, int y) { const float c = (float)getWidth() * 0.5f; return juce::Point<float>((float)x, (float)y).getDistanceFrom({ c, c }) < (k < 1 ? 33.0f : 62.0f); }
void Control::paint(juce::Graphics &g)
{
    auto *pr = panel.proc.param(param); const float v = drawn = pr->getValue(), c = (float)getWidth() * 0.5f, rad = juce::MathConstants<float>::pi / 180;
    if (k < 1) {      /* on the guitar: figures on the skirt, one for each tenth of the way. They turn with the knob and are read below it, where the skirt is free */
        const float span = 290 * rad, r = 25.6f; const auto cap = pt(places::GCAP[at]) - getPosition().toFloat(); g.setFont(panel.font(10.4f, 0));
        { for (int n = 0; n <= 9; n++) { const float a = (v - (float)n / 9.0f) * span, seen = juce::jlimit(0.0f, 1.0f, (cap.getDistanceFrom({ c - r * std::sin(a), c + r * std::cos(a) }) - 23.6f) / 3.0f); if (seen <= 0) continue;      /* a figure goes behind the cap as a whole, it is never cut */
            juce::Graphics::ScopedSaveState turn(g); g.addTransform(juce::AffineTransform::rotation(a, c, c)); const bool here = std::abs(a) < 0.17f; g.setColour(PRINT.withAlpha((here ? 1.0f : 0.80f) * seen)); g.drawText(juce::String(n + 1), juce::Rectangle<float>(c - 9, c + r - 5.5f, 18, 11), juce::Justification::centred, false); } }
        juce::Path m; const float y = c + 32.6f; m.addTriangle(c - 3.6f, y + 5.4f, c + 3.6f, y + 5.4f, c, y); g.setColour(Colour(0xff8a6324)); g.fillPath(m);      /* the mark they are read at */
    } else {      /* stones, as far as it is turned; from the middle where the middle means nothing */
        const bool middle = param == BASS || param == MID || param == TREBLE; const float to = v * (GEMS - 1), from = middle ? (GEMS - 1) * .5f : 0; auto part = [&](float a, float b, float o) { if (b <= a || o <= .01f) return; juce::Graphics::ScopedSaveState s(g); juce::Path w; w.addPieSegment(c - 72, c - 72, 144, 144, (FROM + EACH * (a - .5f)) * rad, (FROM + EACH * (b - .5f)) * rad, 0); g.reduceClipRegion(w); panel.shine(g, *this, Panel::DIAL + at, o); };
        if (to >= from) { const float whole = std::floor(to + 1e-4f); part(from, whole + 1, 1); if (whole < GEMS - 1) part(whole + 1, whole + 2, to - whole); } else { const float whole = std::ceil(to - 1e-4f); part(whole, from + 1, 1); if (whole > 0) part(whole - 1, whole, whole - to); }
        const auto cap = pt(places::CAP[at]) - getPosition().toFloat(); const float a = (FROM + EACH * to) * rad; auto line = [&](float r0, float r1, float w, Colour q) { juce::Path p; p.startNewSubPath(cap.x + r0 * std::sin(a), cap.y - r0 * std::cos(a)); p.lineTo(cap.x + r1 * std::sin(a), cap.y - r1 * std::cos(a)); g.setColour(q); g.strokePath(p, juce::PathStrokeType(w, juce::PathStrokeType::curved, juce::PathStrokeType::rounded)); };
        line(26.8f, 30.4f, 7.0f, MINT.withAlpha(.16f)); line(26.8f, 30.4f, 4.6f, MINT.withAlpha(.34f)); line(26.8f, 30.4f, 3.0f, Colour(0xff0c8f5e)); line(27.2f, 30.0f, 1.5f, INK);      /* and a notch in the cap that points at the last one */
    }
    if (panel.proc.midiLearn.isLearning(pr->getParameterIndex())) { const float r = k < 1 ? 32.0f : 60.0f; g.setColour(MINT); g.drawEllipse(c - r, c - r, 2 * r, 2 * r, 2.5f); }
}
void Control::mouseEnter(const juce::MouseEvent &) { panel.show(param); }
void Control::mouseExit(const juce::MouseEvent &) { if (!open) panel.show(-1); }
void Control::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (e.mods.isCommandDown()) return;      /* (typing a value: swtd::ValueEntry) */
    start = p->getValue(); open = true; swtd::gestureBegin(p); panel.show(param);
}
void Control::mouseDrag(const juce::MouseEvent &e)
{
    if (!open) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, start - (float)e.getDistanceFromDragStartY() / (e.mods.isShiftDown() ? 1100.0f : 240.0f)), to = p->convertTo0to1(p->convertFrom0to1(v));
    if (std::abs(to - p->getValue()) > 1e-6f) p->setValueNotifyingHost(to);
}
void Control::mouseUp(const juce::MouseEvent &) { if (!open) return; open = false; swtd::gestureEnd(panel.proc.param(param)); if (!isMouseOver()) panel.show(-1); }
void Control::mouseDoubleClick(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) return;
    auto *p = panel.proc.param(param); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getDefaultValue()); start = p->getValue();
}
void Control::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w)
{
    const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, p->getValue() + (float)s * (param == FRET ? 1.0f / 12 : 0.02f)); if (std::abs(v - p->getValue()) < 1e-6f) return;
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(v);
}

const char *Pad::lowName(int i) { static const char *n[] = { "SLIDE", "RING", "STOP", "DOWN", "UP", "KNOCK", "SCRATCH" }; return n[juce::jlimit(0, 6, i)]; }
Pad::Pad(Panel &p, Kind kd, int w) : kind(kd), which(w), panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(kd == PLAY ? shownAs(ART, (float)w) : kd == LOW ? juce::String(lowName(w)) : kd == HAND ? "PATTERN" : "PATTERN " + juce::String(w + 1)); }
int Pad::param() const { return kind == PLAY ? ART : kind == HAND ? PATTERN : kind == SLOT ? S1 + which : kind == LOW && which == 0 ? SLIDE : -1; }
juce::String Pad::name() const { if (kind == PLAY) { static const char *n[] = { "OPEN", "MUTE", "HARMONIC", "TREMOLO", "DEAD" }; return n[which]; } return kind == LOW ? juce::String(lowName(which)) : kind == HAND ? juce::String("PATTERN") : shownAs(S1 + which, panel.proc.value(S1 + which)); }
bool Pad::on() const { auto &b = *panel.proc.band; const int low = panel.proc.lowKeys; if (kind == LOW) return (low >> (lg::K_SLIDE - lg::K_OPEN + which) & 1) || (which == 0 && panel.proc.value(SLIDE) > .5f); const bool hand = panel.proc.value(PATTERN) > .5f || (low & (15 << (lg::K_PAT - lg::K_OPEN))); return kind == PLAY ? b.lampArt == which : kind == HAND ? hand : hand && b.lampSlot == which; }
bool Pad::hitTest(int x, int y)
{
    const auto c = getLocalBounds().toFloat().getCentre(); const float u = (float)x + .5f - c.x, v = (float)y + .5f - c.y; if (kind == PLAY || kind == LOW) return std::abs(u) <= 50 && std::abs(v) <= 21;
    return v > -53 && v < 52 && std::abs(u) < (v < -20 ? 52.0f : 52.0f - (v + 20) * .62f);      /* a plectrum gets narrow towards its tip */
}
void Pad::tick(float dt) { const float to = on() ? 1.0f : 0.0f; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 18); if (std::abs(glow - to) < 0.01f) glow = to; const auto n = name(); if (std::abs(glow - shown) > 0.004f || n != seen || (param() >= 0 && panel.proc.midiLearn.isLearning(panel.proc.param(param())->getParameterIndex()))) { seen = n; repaint(); } }
void Pad::paint(juce::Graphics &g)
{
    shown = glow; const float k = juce::jmax(0.0f, glow); const auto c = getLocalBounds().toFloat().getCentre(); panel.shine(g, *this, kind == PLAY ? Panel::BLOCK + which : kind == LOW ? Panel::BLOCK + 5 + which : Panel::PICK + (kind == HAND ? 0 : 1 + which), k);
    if (kind == HAND || kind == SLOT) {      /* what is printed on a plectrum: gold on tortoiseshell, dark on pearl and on light */
        const Colour ink = (kind == HAND ? Colour(0xff2a2724) : FOIL).interpolatedWith(Colour(0xff032318), k); const auto t = name(); juce::StringArray l; if (kind == SLOT && t.containsChar(' ')) { l.add(t.upToFirstOccurrenceOf(" ", false, false)); l.add(t.fromFirstOccurrenceOf(" ", false, false)); } else l.add(t);
        const float h = 15.5f, y0 = c.y - 25 - (l.size() - 1) * 7.5f; auto line = [&](const juce::String &s, float y, float size, float room, float alpha) { auto f = panel.font(size, .03f); if (const float w = juce::GlyphArrangement::getStringWidth(f, s); w > room) f = f.withHorizontalScale(juce::jmax(.76f, room / w)); g.setFont(f); const juce::Rectangle<float> r(c.x - 52, y - 9, 104, 18); g.setColour((k > .5f || kind == HAND ? juce::Colours::white : juce::Colours::black).withAlpha(k > .5f || kind == HAND ? .22f : .85f)); g.drawText(s, r.translated(0, 1.0f), juce::Justification::centred, false); g.setColour(ink.withMultipliedAlpha(alpha)); g.drawText(s, r, juce::Justification::centred, false); };
        for (int i = 0; i < l.size(); i++) line(l[i], y0 + 15 * (float)i, h, i ? 86.0f : 92.0f, 1); if (kind == SLOT) { line(keyName(lg::K_PAT + which), c.y + 7, 12, 60, .92f); juce::Path a; const float y = c.y + 26; a.addTriangle(c.x - 5, y - 3, c.x + 5, y - 3, c.x, y + 4); g.setColour(ink.withMultipliedAlpha(.9f)); g.fillPath(a); } else line(panel.proc.value(PATTERN) > .5f ? "ON" : "OFF", c.y - 7, 12, 60, .92f);
    }
    if (param() >= 0 && panel.proc.midiLearn.isLearning(panel.proc.param(param())->getParameterIndex())) { g.setColour(MINT); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(6), 8, 2.5f); }
}
void Pad::choose()
{
    if (kind == PLAY) { panel.proc.ask(which); panel.set(ART, (float)which); panel.say(shownAs(ART, (float)which)); }
    else if (kind == HAND) { const bool to = panel.proc.value(PATTERN) < .5f; panel.set(PATTERN, to ? 1.0f : 0.0f); panel.say(to ? "HOLD A CHORD" : "PATTERN   OFF"); repaint(); }
    else { panel.proc.askSlot(which); panel.set(SLOT, (float)which); if (panel.proc.value(PATTERN) < .5f) panel.set(PATTERN, 1); panel.say(name()); }
}
void Pad::mouseDown(const juce::MouseEvent &e)
{
    if (kind == LOW && which == 0 && !e.mods.isPopupMenu()) { const bool to = panel.proc.value(SLIDE) < .5f; panel.set(SLIDE, to ? 1.0f : 0.0f); panel.say(to ? "SLIDE   ON" : "SLIDE   OFF"); return; }
    if (kind == LOW && which > 0) { if (!e.mods.isPopupMenu()) { held = true; panel.proc.fromPanel(juce::MidiMessage::noteOn(1, lg::K_SLIDE + which, .85f)); } return; }
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(param())); return; }
    if (kind == SLOT && e.y > getHeight() / 2 + 15) panel.list(*this, S1 + which); else choose();
}
void Pad::mouseUp(const juce::MouseEvent &) { if (held) panel.proc.fromPanel(juce::MidiMessage::noteOff(1, lg::K_SLIDE + which)); held = false; }
void Pad::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w) { if (kind == SLOT) panel.turn(this, S1 + which, -swtd::wheelSteps(this, w)); }

Lamp::Lamp(Panel &p, int pr) : param(pr), panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(DEF[pr].name); }
void Lamp::tick(float dt) { const float to = panel.proc.value(param) > .5f ? 1.0f : 0.0f; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 14); if (std::abs(glow - to) < 0.01f) glow = to; if (std::abs(glow - shown) > 0.004f || panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) repaint(); }
void Lamp::paint(juce::Graphics &g)
{
    shown = glow; const float k = juce::jmax(0.0f, glow); panel.shine(g, *this, Panel::LAMP + (param == TWICE ? 0 : param == SOLO ? 1 : param == MPE ? 2 : param == SPREAD ? 3 : param == LOWKEYS ? 4 : 5), k);
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(MINT); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(1), 6, 2); }
}
void Lamp::mouseDown(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(param)); return; }
    panel.set(param, panel.proc.value(param) > .5f ? 0.0f : 1.0f); panel.say(juce::String(DEF[param].name) + "   " + shownAs(param, panel.proc.value(param)));
}

Words::Words(Panel &p, int pr) : param(pr), panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(DEF[pr].name); }
void Words::tick() { const float v = panel.proc.value(param); if (v != seen) { seen = v; repaint(); } }
void Words::paint(juce::Graphics &g) { g.setFont(panel.font(15, .05f)); glowText(g, shownAs(param, panel.proc.value(param)), getLocalBounds().toFloat().withTrimmedRight(12), INK); juce::Path a; const float x = (float)getWidth() - 12, y = (float)getHeight() * .5f; a.addTriangle(x - 4, y - 2.4f, x + 4, y - 2.4f, x, y + 3); g.setColour(MINT.withAlpha(.75f)); g.fillPath(a); }
void Words::mouseDown(const juce::MouseEvent &e) { if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(param)); return; } panel.list(*this, param); }
void Words::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w) { panel.turn(this, param, -swtd::wheelSteps(this, w)); }

Steps::Steps(Panel &p) : panel(p) { setInterceptsMouseClicks(false, false); }
void Steps::tick() { auto &b = *panel.proc.band; const int s = b.lampStep, t = panel.proc.choice(S1 + juce::jlimit(0, 3, b.lampSlot.load())); if (s != step || t != pat) { step = s; pat = t; repaint(); } }
void Steps::paint(juce::Graphics &g)
{
    const auto &p = lg::PATTERNS[lg::patternFor(pat)];
    for (int i = 0; i < lg::STEPS; i++) { const char c = p.play[i], f = p.force[i]; const bool rest = c == '.' || c == '|'; panel.shine(g, *this, Panel::STEP + i, i == step ? 1.0f : rest ? 0.0f : f >= '8' ? .52f : .28f); }
}

/* ---- the guitar */
Stage::Stage(Panel &p) : panel(p) { setOpaque(true); }
juce::Point<float> Stage::at(float x, float y, float z)
{
    static const float tilt = 13 * juce::MathConstants<float>::pi / 180, ct = std::cos(tilt), st = std::sin(tilt); static constexpr float D = 34;
    static const float oy = [] { const float b = (480 - 292.8f) / (100 * D), dy = st + b * ct, dz = -ct + b * st, t = -ct * D / dz; return -st * D + dy * t; }();      /* the point (.., 496) of the drawing lies at 292.8 */
    const float X = -8.3f + .008f * x, Y = oy + .8f * 4.96f - .008f * y, Z = .8f * z, v = Y + st * D, w = Z - ct * D, dep = v * st - w * ct; return { 750 + 100 * D * X / dep, 480 - 100 * D * (v * ct + w * st) / dep };
}
juce::Point<float> Stage::bridge(int s) { static const float y[6] = { 400, 428, 456, 485, 513, 541 }; return at(406 - (y[s] - 400) * .04f, y[s], .385f); }
juce::Point<float> Stage::onString(int s, float f)
{
    static const float y[6] = { 400, 428, 456, 485, 513, 541 }; const float x = 392 + 1797 * std::pow(2.0f, -juce::jmax(0.0f, f) / 12.0f), end = 472 + 24.4f * (float)s; return at(x, y[s] + (end - y[s]) / 916.0f * (x - 384), juce::jmap(x, 406.0f, 2140.0f, .385f, .525f));
}
/* the guitar without its ground, the smoke behind it. Where the ground is open only the sign's light lies on it: that light and the smoke add up */
static juce::Image cutOut(const pics::Rgb &a, const pics::Rgb &open, juce::Rectangle<int> r, float feather, const pics::Rgb *less = nullptr)
{
    juce::Image im(juce::Image::ARGB, r.getWidth(), r.getHeight(), true, juce::SoftwareImageType()); const juce::Image::BitmapData b(im, juce::Image::BitmapData::writeOnly);
    for (int y = 0; y < r.getHeight(); y++) for (int x = 0; x < r.getWidth(); x++) {
        const int sx = r.getX() + x, sy = r.getY() + y; if (sx < 0 || sy < 0 || sx >= a.w || sy >= a.h) continue; uint8_t c[3]; for (int i = 0; i < 3; i++) { const size_t j = (size_t)((sy * a.w + sx) * 3 + i); c[i] = less != nullptr ? (uint8_t)juce::jmax(0, a.p[j] - less->p[j]) : a.p[j]; } const int o = less != nullptr ? 255 : sy < open.h && sx < open.w ? open.p[(size_t)((sy * open.w + sx) * 3)] : 0;
        float k = 1; if (feather > 0) k = juce::jlimit(0.0f, 1.0f, (float)juce::jmin(juce::jmin(x, r.getWidth() - 1 - x), juce::jmin(y, r.getHeight() - 1 - y)) / feather); const float al = k * (float)juce::jmax(255 - o, (int)c[0], juce::jmax((int)c[1], (int)c[2]));
        ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB((uint8_t)al, (uint8_t)juce::jmin(al, k * c[0]), (uint8_t)juce::jmin(al, k * c[1]), (uint8_t)juce::jmin(al, k * c[2]));
    }
    return im;
}
static const juce::Rectangle<int> SMOKE(440, 0, 1060, 582), SIGN(916, 0, 584, 236); constexpr int FW = 530, FH = 291, FRAMES = 96;
void Stage::fit(int w, int h, const pics::Rgb &dark, const pics::Rgb &lit, const pics::Rgb &open)
{
    const double s = (double)w / W; juce::Image out[7]; auto px = [s](juce::Rectangle<int> r) { return juce::Rectangle<int>::leftTopRightBottom(juce::roundToInt(r.getX() * s), juce::roundToInt(r.getY() * s), juce::roundToInt(r.getRight() * s), juce::roundToInt(r.getBottom() * s)); };
    pics::each(7, [&](int i) { if (i == 0) out[i] = cutOut(dark, open, { 0, 0, w, h }, 0); else if (i == 1) out[i] = cutOut(lit, open, px(SIGN), (float)(18 * s), &dark); else { const auto r = px(selector()); out[i] = pics::clear("sel" + juce::String(i - 2) + "_png", juce::jmax(1, r.getWidth()), juce::jmax(1, r.getHeight())); } });
    front = pics::finished(out[0]); sign = pics::finished(out[1]); for (int i = 0; i < 5; i++) sel[i] = pics::finished(out[i + 2]);
    if (drift.empty()) {      /* the smoke: 96 pictures of a small simulation, the light it stands in, how both become a colour */
        const auto a = pics::load("smoke_jpg"); drift.resize((size_t)(FW * FH * FRAMES)); { const juce::Image::BitmapData b(a, juce::Image::BitmapData::readOnly); pics::each(FRAMES, [&](int f) { const int x0 = f % 12 * FW, y0 = f / 12 * FH; for (int y = 0; y < FH; y++) for (int x = 0; x < FW; x++) drift[(size_t)((f * FH + y) * FW + x)] = b.pixelStride == 1 ? *b.getPixelPointer(x0 + x, y0 + y) : b.getPixelPointer(x0 + x, y0 + y)[1]; }); }
        const auto l = pics::sized("smokelight_png", FW, FH); lamp.resize((size_t)(FW * FH * 3)); for (size_t i = 0; i < lamp.size(); i++) { const float v = (float)l.p[i] / 255; lamp[i] = v * v; } for (int i = 0; i < 256; i++) dense[i] = std::pow((float)i / 255, 1.3333f) * 1.1f;
        for (int i = 0; i < 2048; i++) { const float z = 1.10f * std::pow((float)i / 2047 * 1.1f * .62f, 1.06f), v = z * (2.51f * z + .03f) / (z * (2.43f * z + .59f) + .14f); tone[i] = (uint8_t)juce::roundToInt(255 * std::pow(juce::jlimit(0.0f, 1.0f, v), 1 / 2.2f)); }
        blow();
    }
    repaint();
}
void Stage::blow()
{
    const int f = (int)when % FRAMES, n = (f + 1) % FRAMES; const float q = when - std::floor(when); const uint8_t *a = &drift[(size_t)(f * FH * FW)], *b = &drift[(size_t)(n * FH * FW)]; juce::Image im(juce::Image::RGB, FW, FH, false, juce::SoftwareImageType()); { const juce::Image::BitmapData d(im, juce::Image::BitmapData::writeOnly); const float k = 2047 / 1.1f; const float *l = lamp.data();
        for (int y = 0; y < FH; y++) for (int x = 0; x < FW; x++, a++, b++, l += 3) { const float v = (dense[*a] * (1 - q) + dense[*b] * q) * k; auto t = [&](float z) { return tone[(size_t)juce::jlimit(0, 2047, (int)(v * z))]; }; ((juce::PixelRGB *)d.getPixelPointer(x, y))->setARGB(255, t(l[0]), t(l[1]), t(l[2])); } }
    fume = pics::finished(im);
}
void Stage::pickup(int to) { to = juce::jlimit(0, 4, to); panel.set(PICKUP, (float)to); panel.say(shownAs(PICKUP, (float)to)); }
void Stage::mouseMove(const juce::MouseEvent &e) { setMouseCursor(selector().reduced(14, 8).contains(e.getPosition()) ? juce::MouseCursor::PointingHandCursor : juce::MouseCursor::NormalCursor); }
void Stage::mouseDown(const juce::MouseEvent &e)
{
    if (!selector().reduced(14, 8).contains(e.getPosition())) return; if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(PICKUP)); return; }
    /* the lever goes where the click is: from the neck (top right) to the bridge (bottom left) */
    const auto a = at(543, 733, .3f), b = at(506, 764, .3f), q = e.position; const float t = ((q.x - a.x) * (b.x - a.x) + (q.y - a.y) * (b.y - a.y)) / (a - b).getDistanceSquaredFromOrigin(); const int to = juce::jlimit(0, 4, juce::roundToInt(t * 4)), is = panel.proc.choice(PICKUP); pickup(to == is ? (is + 1) % 5 : to);
}
void Stage::mouseWheelMove(const juce::MouseEvent &e, const juce::MouseWheelDetails &w) { if (selector().contains(e.getPosition())) if (const int s = swtd::wheelSteps(this, w)) pickup(panel.proc.choice(PICKUP) - s); }
void Stage::step(float dt)
{
    due += dt; if (due < 0.031f && !first) return; dt = juce::jmin(due, 0.06f); due = 0; auto &b = *panel.proc.band; float all = 0; const bool was = first; if (first) repaint(); first = false; phase += dt;
    for (int s = 0; s < 6; s++) {
        const float l = std::pow(juce::jlimit(0.0f, 1.0f, b.shown[s].loud.load() * 9.0f), 0.55f); all = juce::jmax(all, l); swing[s] += (l - swing[s]) * juce::jmin(1.0f, dt * (l > swing[s] ? 40.0f : 9.0f)); if (swing[s] < .02f) swing[s] = 0; const float f = b.shown[s].fret.load(); if (f >= 0 && l > .05f) fret[s] = f; else if (swing[s] == 0) fret[s] = -1;
        if (swing[s] > 0 || swingShown[s] > 0 || fret[s] != fretShown[s]) { const auto p = bridge(s), q = onString(s, 2); repaint(juce::Rectangle<float>(p, { (float)W, q.y }).expanded(4, 24).getSmallestIntegerContainer()); }
    }
    neon += (all - neon) * juce::jmin(1.0f, dt * (all > neon ? 14.0f : 3.0f)); if (neon < .01f) neon = 0; const float q = std::round(neon * 24) / 24; if (std::abs(q - neonShown) > 1e-4f) { neonShown = q; repaint(SIGN); } if (const int c = panel.proc.choice(PICKUP); c != selShown) { selShown = c; repaint(selector()); } juce::ignoreUnused(was);
    /* the smoke drifts while something sounds, and for a while after it */
    wind += ((all > .04f ? 1.0f : 0.0f) - wind) * juce::jmin(1.0f, dt * (all > .04f ? 1.6f : .30f)); if (wind < .02f && all <= .04f) wind = 0; waits += dt; if (wind > 0 && waits > .075f && !drift.empty()) { when = std::fmod(when + waits * 9.0f * wind, (float)FRAMES); waits = 0; blow(); repaint(SMOKE); }
}
void Stage::paint(juce::Graphics &g)
{
    g.fillAll(juce::Colours::black); if (!front.isValid()) return;
    const auto clip = g.getClipBounds(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.setOpacity(1); if (fume.isValid() && clip.intersects(SMOKE)) g.drawImage(fume, SMOKE.toFloat()); g.drawImage(front, juce::Rectangle<float>(0, 0, W, H));
    if (neonShown > 0 && clip.intersects(SIGN)) { g.setOpacity(juce::jmin(1.0f, neonShown)); g.drawImage(sign, SIGN.toFloat()); g.setOpacity(1); }
    if (const auto r = selector(); clip.intersects(r)) { g.setOpacity(1); if (const auto &im = sel[juce::jlimit(0, 4, panel.proc.choice(PICKUP))]; im.isValid()) g.drawImage(im, r.toFloat()); }
    for (int s = 0; s < 6; s++) {      /* a sounding string is a blur between the bridge and the finger */
        swingShown[s] = swing[s]; fretShown[s] = fret[s]; if (swing[s] <= 0 || fret[s] < 0) continue; const auto p = bridge(s), q = onString(s, fret[s] < .5f ? 0.0f : fret[s]); const float amp = swing[s] * (4.4f - .42f * (float)s), wob = std::sin(phase * (31 + 7 * (float)s)) * .35f;
        for (int k = -3; k <= 3; k++) { const float o = amp * ((float)k / 3 * .9f + wob * .3f); juce::Path c; c.startNewSubPath(p); const auto m = (p + q) * .5f; c.quadraticTo(m.x, m.y + 2 * o, q.x, q.y); g.setColour(Colour(0xfff2f4ea).withAlpha((std::abs(k) == 3 ? .30f : .13f) * juce::jmin(1.0f, .35f + swing[s]))); g.strokePath(c, juce::PathStrokeType(1.5f - .12f * (float)s)); }
        if (fret[s] >= .5f) { const auto a = onString(s, fret[s]), b = onString(s, juce::jmax(0.0f, fret[s] - 1)); const auto f = a + (b - a) * .42f; if (f.x < (float)W + 20) { const float r = 21, l = juce::jmin(1.0f, swing[s] * 1.5f); juce::ColourGradient h(MINT.withAlpha(.80f * l), f.x, f.y, MINT.withAlpha(0.f), f.x + r, f.y, true); h.addColour(.30, MINT.withAlpha(.52f * l)); h.addColour(.62, MINT.withAlpha(.14f * l)); g.setGradientFill(h); g.fillEllipse(f.x - r, f.y - r, 2 * r, 2 * r); juce::ColourGradient in(juce::Colours::white.withAlpha(.92f * l), f.x, f.y, MINT.withAlpha(0.f), f.x + 7, f.y, true); g.setGradientFill(in); g.fillEllipse(f.x - 7, f.y - 7, 14, 14); } }
    }
}

Panel::Panel(GuitarProcessor &p) : proc(p), stage(*this), steps(*this)
{
    setSize(W, H); setOpaque(true);
    { const auto m = pics::data("BarlowSemiBold_ttf"); face = juce::Typeface::createSystemTypefaceFor(m.getData(), m.getSize()); }
    stage.setBounds(0, 0, W, BOARD); addAndMakeVisible(stage);
    auto knob = [&](int pr, juce::Point<float> c, float k, int i) { auto *q = controls.add(new Control(*this, pr, k, i)); const int s = k < 1 ? 84 : 144; q->setBounds(juce::roundToInt(c.x) - s / 2, juce::roundToInt(c.y) - s / 2, s, s); addAndMakeVisible(q); };
    { int i = 0; for (int pr : { VOL, TONE, MUTE }) { knob(pr, pt(places::GKNOB[i]), .5f, i); i++; } } for (int i = 0; i < 14; i++) knob(rowK[i], pt(places::KNOB[i]), 1, i);
    auto pad = [&](Pad::Kind kd, int i, int piece) { auto *q = pads.add(new Pad(*this, kd, i)); q->setBounds(place(piece)); addAndMakeVisible(q); };
    for (int i = 0; i < 5; i++) { pad(Pad::PLAY, i, BLOCK + i); if (!proc.band->ready(i)) pads.getLast()->setVisible(false); } for (int i = 0; i < 7; i++) pad(Pad::LOW, i, BLOCK + 5 + i); pad(Pad::HAND, 0, PICK); for (int i = 0; i < 4; i++) pad(Pad::SLOT, i, PICK + 1 + i);
    { int i = 0; for (int pr : { TWICE, SOLO, MPE, SPREAD, LOWKEYS }) { auto *a = lamps.add(new Lamp(*this, pr)); a->setBounds(LAMPX - 20, LAMPY[i++] - 14, pr == TWICE || pr == SPREAD ? 118 : pr == LOWKEYS ? 128 : 90, 28); addAndMakeVisible(a); } { auto *a = lamps.add(new Lamp(*this, HOLD)); a->setBounds(HOLDX - 18, LAMPY[4] - 14, 90, 28); addAndMakeVisible(a); } }
    steps.setBounds(790, 430, 684, 32); addAndMakeVisible(steps);
    for (int i = 0; i < 2; i++) { auto *q = words.add(new Words(*this, i ? SPEED : SHAPE)); q->setBounds(1337, i ? 520 : 480, 142, 28); addAndMakeVisible(q); }
    help.withTuning(proc.tuning).withManual(kManual, "LUFTGITARRE"); help.setBounds(1367, 788, 28, 28); addAndMakeVisible(help); kofi.setBounds(1405, 788, 28, 28); addAndMakeVisible(kofi);
    entry.setBounds(NAME.reduced(3, 4)); entry.setFont(font(20)); entry.setJustification(juce::Justification::centred); entry.setInputRestrictions(24); entry.setSelectAllWhenFocused(true); entry.setTextToShowWhenEmpty("NAME", MINT.withAlpha(0.4f));
    entry.setColour(juce::TextEditor::backgroundColourId, Colour(0xff07120e)); entry.setColour(juce::TextEditor::outlineColourId, MINT.withAlpha(0.5f)); entry.setColour(juce::TextEditor::focusedOutlineColourId, MINT); entry.setColour(juce::TextEditor::textColourId, INK); entry.setColour(juce::TextEditor::highlightColourId, MINT.withAlpha(0.35f)); entry.setColour(juce::TextEditor::highlightedTextColourId, juce::Colours::white);
    entry.onReturnKey = [this] { done(true); }; entry.onEscapeKey = [this] { done(false); }; addChildComponent(entry);
    startTimerHz(60);
}
std::vector<szoom::Section> Panel::sections()
{
    std::vector<szoom::Section> v; for (auto &q : GROUPS) { const float x = places::KNOB[q.from].x - 80, w = places::KNOB[q.to].x + 80 - x, y = TITLE[q.row]; v.push_back({ { x, y - 12, w, 156 }, juce::Rectangle<float>(x, y - 9, w, 18).withSizeKeepingCentre(100, 18) }); } return v;
}
juce::Rectangle<int> Panel::place(int i)
{
    auto box = [](places::At a, int w, int h) { return juce::Rectangle<int>(juce::roundToInt(a.x) - w / 2, juce::roundToInt(a.y) - h / 2, w, h); };
    return i < PICK ? box(places::BLOCK[i], 120, 62) : i < STEP ? box(places::PICK[i - PICK], 124, 126) : i < LAMP ? box({ places::STEP0 + places::STEPX * (float)(i - STEP), places::STEPY }, 20, 28) : i == LAMP + 5 ? box({ (float)HOLDX, (float)LAMPY[4] }, 36, 36) : i < DIAL ? box({ (float)LAMPX, (float)LAMPY[i - LAMP] }, 36, 36) : box(places::KNOB[i - DIAL], 144, 144);
}
void Panel::shine(juce::Graphics &g, const juce::Component &c, int i, float o) const { const auto &im = look().piece[i]; if (o <= 0.004f || !im.isValid()) return; g.setOpacity(juce::jmin(1.0f, o)); g.drawImage(im, (place(i) - c.getPosition()).toFloat()); g.setOpacity(1); }
void Panel::fit(double s, double near)
{
    bool changed = zoomed != (near > 0); zoomed = near > 0; near = juce::jmin(near, 2.0);
    if (std::abs(s - plain.px) > 1e-4) { make(plain, s, true); changed = true; } if (zoomed && near <= s) near = s;
    if (zoomed && std::abs(near - closer.px) > 1e-4) { make(closer, near, false); changed = true; } if (changed) repaint();
}
void Panel::make(Look &l, double s, bool guitar)
{
    const int w = juce::jmax(1, juce::roundToInt(W * s)), h = juce::jmax(1, juce::roundToInt(H * s)), hs = juce::jmax(1, juce::roundToInt(BOARD * s)); l.px = s; pics::Rgb a[3]; pics::each(3, [&](int i) { a[i] = i < 2 ? pics::sized(i ? "lit_jpg" : "panel_jpg", w, h) : pics::sized("ground_png", w, hs); });
    l.dark = pics::finished(pics::image(a[0])); juce::Image out[PIECES];
    pics::each(PIECES, [&](int i) { const auto r = place(i); const auto q = juce::Rectangle<int>::leftTopRightBottom(juce::roundToInt(r.getX() * s), juce::roundToInt(r.getY() * s), juce::roundToInt(r.getRight() * s), juce::roundToInt(r.getBottom() * s)); out[i] = cutOut(a[1], a[2], q, (float)((i < STEP ? 7 : i < LAMP ? 5 : 8) * s)); });
    for (int i = 0; i < PIECES; i++) l.piece[i] = pics::finished(out[i]); if (guitar) stage.fit(w, hs, a[0], a[1], a[2]);
}
void Panel::paint(juce::Graphics &g)
{
    g.fillAll(juce::Colours::black); if (const auto &d = look().dark; d.isValid()) { juce::Graphics::ScopedSaveState k(g); g.reduceClipRegion(0, BOARD - 14, W, H - BOARD + 14); g.drawImage(d, juce::Rectangle<float>(0, 0, W, H)); }
    const juce::String t = shown >= 0 ? juce::String(DEF[shown].name) + "  " + shownAs(shown, proc.value(shown)) : note.isNotEmpty() ? note : !proc.loaded() ? juce::String("LOADING") : soundName(); const auto r = DISPLAY.toFloat();
    { auto f = font(19, .04f); if (const float w = juce::GlyphArrangement::getStringWidth(f, t), room = (float)NAME.getWidth() - 4; w > room) f = f.withHeight(juce::jmax(12.0f, 19 * room / w)); g.setFont(f); } glowText(g, t, NAME.toFloat(), INK);
    auto arrow = [&](juce::Rectangle<int> b, float d) { const auto c = b.getCentre().toFloat(); juce::Path p; p.addTriangle(c.x - d * 4, c.y - 7, c.x - d * 4, c.y + 7, c.x + d * 7, c.y); g.setColour(MINT.withAlpha(0.9f)); g.fillPath(p); }; arrow(PREV, -1); arrow(NEXT, 1);
    { const auto b = SAVE.toFloat().reduced(1); g.setColour(Colour(0xff060908).withAlpha(.72f)); g.fillRoundedRectangle(b, 5); g.setColour(GOLD.withAlpha(.85f)); g.drawRoundedRectangle(b, 5, 1.2f); g.setFont(font(14.5f, .08f)); g.setColour(FOIL); g.drawText(entry.isVisible() ? "OK" : "SAVE", b, juce::Justification::centred, false); }
    { juce::Graphics::ScopedSaveState s(g); juce::Path c; c.addRoundedRectangle(r, 4); g.reduceClipRegion(c); g.setGradientFill(juce::ColourGradient(juce::Colours::white.withAlpha(0.09f), r.getX() + 40, r.getY(), juce::Colours::transparentWhite, r.getX() + 72, r.getBottom() + 6, false)); g.fillRect(r); }
}
void Panel::show(int p) { shown = p; repaint(DISPLAY.expanded(2)); }
void Panel::say(const juce::String &t, double ms) { note = t; noteEnd = juce::Time::getMillisecondCounterHiRes() + ms; repaint(DISPLAY.expanded(2)); }
void Panel::set(int p, float v) { auto *q = proc.param(p); const float to = q->convertTo0to1(v); if (std::abs(to - q->getValue()) < 1e-6f) return; swtd::gestureTouch(this, q); q->setValueNotifyingHost(to); }
static int seenAs(int p, int v) { return p >= S1 && p <= S4 ? lg::patternFor(v) : v; }
static bool offered(int p, int v) { return seenAs(p, v) == v; }
void Panel::turn(juce::Component *who, int p, int n) { if (n == 0) return; juce::ignoreUnused(who); const int hi = (int)DEF[p].hi, to = juce::jlimit(0, hi, seenAs(p, proc.choice(p)) + n), v = offered(p, to) ? to : juce::jlimit(0, hi, to + (n > 0 ? 1 : -1)); set(p, (float)v); say(shownAs(p, (float)v)); }
void Panel::list(juce::Component &c, int p)
{
    juce::PopupMenu m; for (int i = 0; i <= (int)DEF[p].hi; i++) if (offered(p, i)) m.addItem(i + 1, shownAs(p, (float)i), true, seenAs(p, proc.choice(p)) == i); juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(&c), [me, p](int r) { if (me != nullptr && r > 0) { me->set(p, (float)(r - 1)); me->say(shownAs(p, (float)(r - 1))); } });
}
/* the row: the built-in sounds, then the player's own */
void Panel::step(int d)
{
    done(false); const auto own = userpresets::names(); const int f = proc.getNumPrograms(), n = f + own.size(); const auto u = proc.userName(); const int at = u.isNotEmpty() && own.contains(u) ? f + own.indexOf(u) : proc.program.load(), to = (at + d + n) % n;
    if (to < f) proc.setCurrentProgram(to); else userpresets::load(proc, own[to - f]);
}
void Panel::askName() { entry.setText(proc.userName(), false); entry.setVisible(true); entry.grabKeyboardFocus(); repaint(DISPLAY); }
void Panel::done(bool keep)
{
    if (!entry.isVisible()) return;
    const auto t = entry.getText(); if (keep && t.trim().isEmpty()) return;
    entry.setVisible(false); repaint(DISPLAY); if (keep) say(userpresets::save(proc, t, proc.userName()).isNotEmpty() ? "SAVED" : "NOT SAVED");
}
void Panel::menu()
{
    enum { ASK = 1, OVER, DEL, OPEN, FACTORY = 100, OWN = 1000 }; const auto u = proc.userName(); const auto own = userpresets::names(); juce::PopupMenu m;
    for (int i = 0; i < proc.getNumPrograms(); i++) m.addItem(FACTORY + i, proc.getProgramName(i), true, u.isEmpty() && i == proc.program);
    if (!own.isEmpty()) { m.addSectionHeader("YOUR SOUNDS"); for (int i = 0; i < own.size(); i++) m.addItem(OWN + i, own[i], true, own[i] == u); }
    m.addSeparator(); if (u.isNotEmpty()) m.addItem(OVER, "Save \"" + u + "\""); m.addItem(ASK, "Save as..."); if (u.isNotEmpty() && own.contains(u)) { juce::PopupMenu d; d.addItem(DEL, "Yes, delete it"); m.addSubMenu("Delete \"" + u + "\"", d); } m.addItem(OPEN, "Open the folder");
    juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(DISPLAY)), [me, own, u](int r) {
        if (me == nullptr || r == 0) return;
        auto &p = me->proc;
        if (r >= OWN) userpresets::load(p, own[r - OWN]); else if (r >= FACTORY) p.setCurrentProgram(r - FACTORY); else if (r == ASK) me->askName();
        else if (r == OVER) me->say(userpresets::save(p, u, u).isNotEmpty() ? "SAVED" : "NOT SAVED"); else if (r == DEL) { userpresets::file(u).moveToTrash(); p.setCurrentProgram(p.program); }
        else if (r == OPEN) { userpresets::folder().createDirectory(); userpresets::folder().startAsProcess(); }
    });
}
juce::String Panel::at(juce::Point<int> p) const { return SAVE.contains(p) ? "SAVE" : NAME.contains(p) ? "THE DISPLAY" : ""; }
void Panel::mouseDown(const juce::MouseEvent &e)
{
    const auto q = e.getPosition(); if (SAVE.contains(q)) { if (entry.isVisible()) done(true); else askName(); } else if (PREV.contains(q)) step(-1); else if (NEXT.contains(q)) step(1); else if (DISPLAY.contains(q)) menu(); else done(false);
}
void Help::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1); const bool over = isMouseOver(); g.setColour(Colour(0xff080b0a).withAlpha(over ? 1.0f : 0.85f)); g.fillEllipse(c); g.setColour(GOLD.withAlpha(over ? 1.0f : 0.85f)); g.drawEllipse(c.reduced(0.6f), 1.2f);
    g.setFont(juce::Font(juce::FontOptions(c.getWidth() * 0.68f, juce::Font::bold))); g.drawText("?", c.translated(0, -0.3f), juce::Justification::centred);
}
void Coffee::paint(juce::Graphics &g) { swtd::KofiButton::paint(g); }
void Panel::tick(float dt)
{
    if (proc.ear.tell.exchange(false)) { proc.param(MPE)->setValueNotifyingHost(1.0f); say("MPE   ON"); }      /* an MPE keyboard was noticed */
    stage.step(dt); for (auto *k : pads) k->tick(dt); for (auto *k : lamps) k->tick(dt); for (auto *k : words) k->tick(); steps.tick();
    for (auto *c : controls) { auto *p = proc.param(c->param); if (std::abs(p->getValue() - c->drawn) > 1e-5f) { c->repaint(); if (c->param == shown) repaint(DISPLAY); } else if (proc.midiLearn.isLearning(p->getParameterIndex())) c->repaint(); }
    if (note.isNotEmpty() && juce::Time::getMillisecondCounterHiRes() > noteEnd) { note = {}; repaint(DISPLAY); }
    if (const auto now = proc.loaded() ? soundName() : juce::String("LOADING"); seen != now) { seen = now; repaint(DISPLAY); }
}
void Panel::timerCallback() { const double now = juce::Time::getMillisecondCounterHiRes(); const float dt = last > 0 ? (float)juce::jlimit(0.001, 0.05, (now - last) * 0.001) : 0.016f; last = now; tick(dt); }

GuitarEditor::GuitarEditor(GuitarProcessor &p) : AudioProcessorEditor(p), panel(p), zoom(*this, panel, Panel::W, Panel::H, MINT, MINT), proc(p)
{
    addAndMakeVisible(panel); zoom.setSections(Panel::sections());
    setResizable(true, true); setResizeLimits(Panel::W * 2 / 5, Panel::H * 2 / 5, Panel::W * 2, Panel::H * 2); getConstrainer()->setFixedAspectRatio((double)Panel::W / Panel::H);
    const bool kept = proc.uiScale > 0.1; double s = kept ? proc.uiScale : winsize::last(0);
    if (auto *d = juce::Desktop::getInstance().getDisplays().getPrimaryDisplay()) { const auto a = d->userArea; const double part = s > 0.1 ? 0.92 : 0.70, most = juce::jmin(a.getWidth() * part / Panel::W, a.getHeight() * part / Panel::H); s = s > 0.1 ? juce::jmin(s, most) : juce::jmin(1.0, most); }
    if (s <= 0.1) s = 0.8;
    s = juce::jlimit(0.4, 2.0, s); setSize(juce::roundToInt(Panel::W * s), juce::roundToInt(Panel::H * s)); ready = true; sharp();
    tips = std::make_unique<swtd::Tips>(this, "luftgitarre", kTips);
    tips->setFinder([this](juce::Component &c, juce::Point<int> at) {
        swtd::Found f; if (auto *k = dynamic_cast<Control *>(&c)) { f.param = proc.param(k->param); f.label = DEF[k->param].name; }
        else if (auto *b = dynamic_cast<Pad *>(&c)) f.label = b->kind == Pad::PLAY ? shownAs(ART, (float)b->which) : b->kind == Pad::LOW ? juce::String(Pad::lowName(b->which)) : b->kind == Pad::HAND ? "PATTERN" : "THE FOUR PATTERNS";
        else if (auto *a = dynamic_cast<Lamp *>(&c)) f.label = DEF[a->param].name; else if (auto *w = dynamic_cast<Words *>(&c)) f.label = DEF[w->param].name;
        else if (&c == &panel.stage) f.label = Stage::selector().reduced(14, 8).contains(at) ? "PICKUP" : ""; else if (&c == &panel) f.label = panel.at(at);
        return f; });
    values = std::make_unique<swtd::ValueEntry>(this, *tips);
    welcome::firstRun("LUFTGITARRE", false);
    if (welcome::pending("LUFTGITARRE")) {
        welcome::Card::Info i; i.plugin = "LUFTGITARRE"; i.title = "Luftgitarre"; i.signature = { "MIDNIGHT TOLL", "GLASS HOTEL", "OPEN ROAD" }; i.glow = MINT;
        card = std::make_unique<welcome::Card>(i); card->onClose = [me = juce::Component::SafePointer<GuitarEditor>(this)] { if (me != nullptr) me->card.reset(); }; addAndMakeVisible(*card); card->setBounds(getLocalBounds());
    }
}
GuitarEditor::~GuitarEditor() { stopTimer(); if (proc.uiScale > 0.1) winsize::remember(proc.uiScale); }
double GuitarEditor::wanted() const
{
    double screen = 1; if (auto *d = juce::Desktop::getInstance().getDisplays().getDisplayForRect(getScreenBounds())) screen = d->scale;
    return juce::jlimit(0.3, 2.5, (double)getWidth() / Panel::W * screen * (double)juce::jmax(0.1f, juce::Component::getApproximateScaleFactorForComponent(this)));
}
void GuitarEditor::timerCallback()      /* also when the window moves to a screen with other pixels */
{
    const double s = wanted(), near = zoom.zoomedSection() < 0 ? 0.0 : s * panel.getTransform().mat00 * Panel::W / juce::jmax(1, getWidth());
    if (std::abs(near - nearBefore) < 1e-4) panel.fit(s, near);      /* (under way to a section: wait) */
    nearBefore = near; startTimer(150);
}
void GuitarEditor::resized()
{
    const float s = (float)getWidth() / (float)Panel::W; panel.setTopLeftPosition(0, 0); zoom.resized(); if (card != nullptr) card->setBounds(getLocalBounds());
    if (ready) { proc.uiScale = s; startTimer(160); }       /* while it is drawn larger the pictures only stretch */
}
