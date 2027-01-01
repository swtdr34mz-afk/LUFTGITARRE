/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (LUFTGITARRE) */
/* The player's own sounds: one small file each, in Documents/swtdr34mz/LUFTGITARRE/Presets (they stay through every update). VOLUME and MPE are not part of a sound. */
#pragma once
#include "PluginProcessor.h"
#include "SwtdFolder.h"

namespace userpresets {
inline juce::File folder()
{
    const juce::File now = swtd::folder::of("LUFTGITARRE").getChildFile("Presets");
    return now;
}
inline juce::File file(const juce::String &name) { return folder().getChildFile(name + ".luft"); }
inline juce::StringArray names()
{
    juce::StringArray n; for (auto &f : folder().findChildFiles(juce::File::findFiles, false, "*.luft")) n.add(f.getFileNameWithoutExtension());
    n.sortNatural(); return n;
}
/* returns the name it was kept under, empty if it could not be written; over = this one may be replaced */
inline juce::String save(GuitarProcessor &p, juce::String name, const juce::String &over)
{
    name = juce::File::createLegalFileName(name.trim()).trim().substring(0, 24).trimCharactersAtEnd(". ").toUpperCase(); if (name.isEmpty()) return {};
    juce::String n = name; for (int i = 2; n != over && file(n).exists(); i++) n = name + " " + juce::String(i);
    juce::XmlElement x("LUFTGITARRE"); x.setAttribute("format", 1);
    for (int i = 0; i < lgp::NPARAM; i++) if (lgp::ofTheSound(i)) x.setAttribute(lgp::DEF[i].id, i == lgp::ART ? (double)p.hand() : (double)p.value(i));
    if (!folder().createDirectory() || !x.writeTo(file(n))) return {};
    p.setUserName(n); return n;
}
inline bool load(GuitarProcessor &p, const juce::String &name)
{
    const auto x = juce::parseXML(file(name)); if (x == nullptr || !x->hasTagName("LUFTGITARRE")) return false;
    for (int i = 0; i < lgp::NPARAM; i++) if (lgp::ofTheSound(i)) { auto *q = p.param(i); double v = x->getDoubleAttribute(lgp::DEF[i].id, lgp::DEF[i].def); if (!std::isfinite(v)) v = lgp::DEF[i].def; q->setValueNotifyingHost(q->convertTo0to1(juce::jlimit(lgp::DEF[i].lo, lgp::DEF[i].hi, (float)v))); }
    p.setUserName(name); return true;
}
}
