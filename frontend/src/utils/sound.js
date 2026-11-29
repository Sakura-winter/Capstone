// Web Audio API keyboard mechanical switch sound synthesizer
// Highly realistic, zero external audio asset loading needed, zero latency

let audioCtx = null;

function getAudioContext() {
  if (!audioCtx) {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (AudioContextClass) {
      audioCtx = new AudioContextClass();
    }
  }
  if (audioCtx && audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

/**
 * Plays a realistic tactile mechanical keyboard click sound.
 * Combines:
 * 1. A short, crisp transient pop (switch actuation)
 * 2. A filtered noise burst (keycap bottoming out)
 * 3. Subtle resonant body tone (switch spring/housing resonance)
 */
export function playKeyboardClick(variant = 'default') {
  try {
    const ctx = getAudioContext();
    if (!ctx) return;

    const now = ctx.currentTime;

    // Slight random pitch variation (like hitting different keys on a physical keyboard)
    const pitchVariation = 0.95 + Math.random() * 0.1;

    // 1. Transient Click (Actuation click)
    const osc = ctx.createOscillator();
    const oscGain = ctx.createGain();

    osc.type = 'triangle';
    osc.frequency.setValueAtTime(1400 * pitchVariation, now);
    osc.frequency.exponentialRampToValueAtTime(120, now + 0.022);

    oscGain.gain.setValueAtTime(0.28, now);
    oscGain.gain.exponentialRampToValueAtTime(0.001, now + 0.025);

    osc.connect(oscGain);
    oscGain.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + 0.025);

    // 2. Tactile Noise Thud (Key bottom-out snap)
    const bufferSize = Math.floor(ctx.sampleRate * 0.035);
    const noiseBuffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const output = noiseBuffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      output[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufferSize * 0.15));
    }

    const whiteNoise = ctx.createBufferSource();
    whiteNoise.buffer = noiseBuffer;

    // Highpass + Bandpass to simulate Cherry MX blue/brown clicky tactile feel
    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(2600 * pitchVariation, now);
    filter.Q.setValueAtTime(3.2, now);

    const noiseGain = ctx.createGain();
    noiseGain.gain.setValueAtTime(0.35, now);
    noiseGain.gain.exponentialRampToValueAtTime(0.001, now + 0.035);

    whiteNoise.connect(filter);
    filter.connect(noiseGain);
    noiseGain.connect(ctx.destination);

    whiteNoise.start(now);
    whiteNoise.stop(now + 0.035);

    // 3. Subtle deep chassis thud (resonance of the keyboard case)
    const subOsc = ctx.createOscillator();
    const subGain = ctx.createGain();

    subOsc.type = 'sine';
    subOsc.frequency.setValueAtTime(280 * pitchVariation, now);
    subOsc.frequency.exponentialRampToValueAtTime(60, now + 0.04);

    subGain.gain.setValueAtTime(0.22, now);
    subGain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);

    subOsc.connect(subGain);
    subGain.connect(ctx.destination);

    subOsc.start(now);
    subOsc.stop(now + 0.04);

  } catch (err) {
    // Graceful fallback if Web Audio is unsupported or restricted
    console.debug('Keyboard audio feedback:', err);
  }
}
