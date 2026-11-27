---
name: audio-dsp-vst-plugin
description: "Pengembangan plugin audio DSP VST3/CLAP C++ JUCE, biquad filter, dan reverb."
---

# 🎛️ Audio DSP & VST3/CLAP Plugin Development

Modul keahlian tingkat lanjut untuk merancang, mengimplementasikan, dan mengoptimalkan plugin audio Digital Signal Processing (DSP) standar industri menggunakan framework C++ JUCE, CLAP, dan VST3 SDK.

---

## 1. Lingkup Keahlian & Arsitektur
- **Pemrosesan Audio Real-Time**: Pemahaman buffer sirkular, sample rate (44.1kHz - 192kHz), block-based processing, dan penghindaran alokasi memori pada audio thread (zero-allocation rule).
- **Filter Digital Biquad (IIR & FIR)**: Desain filter Low-Pass, High-Pass, Band-Pass, Peaking EQ berbasis Direct Form I & II serta optimasi transposed structure.
- **Efek Spasial & Modulasi**: Implementasi delay buffer terinterpolasi (linear & hermite), chorus/flanger LFO, dan FDN (Feedback Delay Network) algorithmic reverb.
- **GUI & Parameter State Management**: Desain antarmuka responsif berbasis OpenGL/Software canvas, parameter automation, thread-safe value tree (ValueTree / APVTS), dan preset serialisasi XML/JSON.

---

## 2. Implementasi Filter Biquad C++ Real-Time

Contoh implementasi filter Biquad Direct Form II Transposed yang thread-safe dan efisien:

```cpp
#pragma once
#include <cmath>
#include <vector>

class BiquadFilter {
public:
    enum class FilterType { LowPass, HighPass, Peaking };

    void calculateCoefficients(FilterType type, float sampleRate, float frequency, float q, float gainDb = 0.0f) {
        const float omega = 2.0f * 3.14159265358979323846f * frequency / sampleRate;
        const float cosOmega = std::cos(omega);
        const float sinOmega = std::sin(omega);
        const float alpha = sinOmega / (2.0f * q);
        const float A = std::pow(10.0f, gainDb / 40.0f);

        float a0 = 1.0f;
        switch (type) {
            case FilterType::LowPass:
                b0 = (1.0f - cosOmega) * 0.5f;
                b1 = 1.0f - cosOmega;
                b2 = (1.0f - cosOmega) * 0.5f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosOmega;
                a2 = 1.0f - alpha;
                break;
            case FilterType::HighPass:
                b0 = (1.0f + cosOmega) * 0.5f;
                b1 = -(1.0f + cosOmega);
                b2 = (1.0f + cosOmega) * 0.5f;
                a0 = 1.0f + alpha;
                a1 = -2.0f * cosOmega;
                a2 = 1.0f - alpha;
                break;
            case FilterType::Peaking:
                b0 = 1.0f + alpha * A;
                b1 = -2.0f * cosOmega;
                b2 = 1.0f - alpha * A;
                a0 = 1.0f + alpha / A;
                a1 = -2.0f * cosOmega;
                a2 = 1.0f - alpha / A;
                break;
        }

        // Normalisasi koefisien terhadap a0
        const float invA0 = 1.0f / a0;
        b0 *= invA0; b1 *= invA0; b2 *= invA0;
        a1 *= invA0; a2 *= invA0;
    }

    inline float processSample(float inSample) noexcept {
        // Direct Form II Transposed (Numeric Stability)
        float outSample = b0 * inSample + s1;
        s1 = b1 * inSample - a1 * outSample + s2;
        s2 = b2 * inSample - a2 * outSample;
        return outSample;
    }

    void reset() noexcept { s1 = 0.0f; s2 = 0.0f; }

private:
    float b0 = 1.0f, b1 = 0.0f, b2 = 0.0f;
    float a1 = 0.0f, a2 = 0.0f;
    float s1 = 0.0f, s2 = 0.0f;
};
```

---

## 3. Integrasi JUCE AudioProcessor & APVTS

Snippet implementasi audio block loop standar JUCE:

```cpp
void AudioPluginAudioProcessor::processBlock(juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages) {
    juce::ScopedNoDenormals noDenormals;
    const int totalNumInputChannels  = getTotalNumInputChannels();
    const int totalNumOutputChannels = getTotalNumOutputChannels();

    for (auto i = totalNumInputChannels; i < totalNumOutputChannels; ++i)
        buffer.clear(i, 0, buffer.getNumSamples());

    const float cutoffFreq = *parameters.getRawParameterValue("CUTOFF");
    const float qFactor    = *parameters.getRawParameterValue("Q");

    for (int channel = 0; channel < totalNumInputChannels; ++channel) {
        auto* channelData = buffer.getWritePointer(channel);
        filters[channel].calculateCoefficients(BiquadFilter::FilterType::LowPass, getSampleRate(), cutoffFreq, qFactor);

        for (int sample = 0; sample < buffer.getNumSamples(); ++sample) {
            channelData[sample] = filters[channel].processSample(channelData[sample]);
        }
    }
}
```

---

## 4. Best Practices Real-Time DSP Audio
1. **Dilarang Keras Alokasi Memori**: Jangan pernah memanggil `malloc`, `new`, `std::vector::push_back`, atau lock mutex di audio processing thread untuk mencegah audio glitches / buffer under-runs.
2. **Mitigasi Denormal Numbers**: Gunakan `juce::ScopedNoDenormals` atau `_MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON)` untuk menghindari perlambatan CPU hingga 100x pada floating-point mendekati nol.
3. **Parameter Smoothing**: Terapkan linear atau exponential smoothing pada parameter slider untuk mencegah *zipper noise* saat fader digeser.
4. **SIMD Vectorization**: Gunakan `juce::dsp::SIMDRegister` atau AVX/SSE untuk memproses 4-8 sample audio sekaligus per siklus clock.

---

## 5. Referensi Tools & SDK
- **JUCE Framework**: Framework cross-platform VST3/AU/AAX/Standalone terdepan.
- **CLAP (CLever Audio Plugin)**: Standar plugin modern open-source dengan dukungan non-destructive automation.
- **Plugindoctor**: Software analisis frekuensi respons, harmonic distortion, phase response, dan bit-accuracy.
- **FAUST (Functional Audio Stream)**: Bahasa pemrograman fungsional untuk prototipe algoritma DSP cepat.
