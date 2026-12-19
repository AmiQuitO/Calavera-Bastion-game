"""Procedural Dia de los Muertos sound effects & 6/8 Mexican guitar synth music."""

from __future__ import annotations

import numpy as np
import pygame


class SoundBank:
    def __init__(self) -> None:
        self.enabled = False
        self.muted = False
        self.music_on = True
        self.sfx_volume = 1.0
        self.music_volume = 0.8
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_tracks: dict[tuple[int, str], pygame.mixer.Sound] = {}
        self._music_channel: pygame.mixer.Channel | None = None
        self._current_track: tuple[int, str] | None = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(14)
            self._music_channel = pygame.mixer.Channel(13)
            self.enabled = True
            self._build_sounds()
            self._build_adaptive_music()
        except Exception:
            self.enabled = False

    def _make_sound(self, mono: np.ndarray, volume: float = 0.24) -> pygame.mixer.Sound:
        clipped = np.clip(mono * volume, -1.0, 1.0)
        pcm = (clipped * 32767).astype(np.int16)
        init = pygame.mixer.get_init()
        channels = init[2] if init else 2
        if channels == 2:
            pcm = np.column_stack((pcm, pcm))
        return pygame.sndarray.make_sound(np.ascontiguousarray(pcm))

    def _build_sounds(self) -> None:
        sr = 22050
        rng = np.random.default_rng(19)

        # Shoot (bow twang / musket snap)
        t = np.linspace(0, 0.06, int(sr * 0.06), endpoint=False)
        freq = np.linspace(680, 240, len(t))
        self._sounds["shoot"] = self._make_sound(np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 42), 0.13)

        # Zap (magic bolt)
        t = np.linspace(0, 0.10, int(sr * 0.10), endpoint=False)
        wave = (np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 28)
        self._sounds["zap"] = self._make_sound(wave, 0.13)

        # Boom (mortar)
        t = np.linspace(0, 0.18, int(sr * 0.18), endpoint=False)
        freq = np.linspace(185, 48, len(t))
        wave = (np.sin(2 * np.pi * np.cumsum(freq) / sr) + rng.uniform(-0.35, 0.35, len(t))) * np.exp(-t * 16)
        self._sounds["boom"] = self._make_sound(wave, 0.20)

        # Coin / Sell
        t1 = np.linspace(0, 0.06, int(sr * 0.06), endpoint=False)
        t2 = np.linspace(0, 0.09, int(sr * 0.09), endpoint=False)
        w1 = np.sin(2 * np.pi * 784 * t1) * np.exp(-t1 * 18)
        w2 = np.sin(2 * np.pi * 1046.5 * t2) * np.exp(-t2 * 16)
        self._sounds["coin"] = self._make_sound(np.concatenate([w1, w2]), 0.17)

        # Build / Upgrade
        t = np.linspace(0, 0.12, int(sr * 0.12), endpoint=False)
        wave = (np.sin(2 * np.pi * 330 * t) + 0.7 * np.sin(2 * np.pi * 495 * t)) * np.exp(-t * 18)
        self._sounds["build"] = self._make_sound(wave, 0.19)

        # Trumpet (Grito / Mariachi fanfare)
        t = np.linspace(0, 0.32, int(sr * 0.32), endpoint=False)
        vib = 1.0 + 0.025 * np.sin(2 * np.pi * 14 * t)
        f_tr = np.where(t < 0.11, 523.25, 659.25) * vib
        brass = (
            np.sin(2 * np.pi * np.cumsum(f_tr) / sr)
            + 0.55 * np.sin(4 * np.pi * np.cumsum(f_tr) / sr)
            + 0.30 * np.sin(6 * np.pi * np.cumsum(f_tr) / sr)
        ) * np.minimum(1.0, t * 28) * np.exp(-t * 4.5)
        self._sounds["trumpet"] = self._make_sound(brass, 0.18)

        # Bell (Campana de los Muertos toll)
        t = np.linspace(0, 0.55, int(sr * 0.55), endpoint=False)
        bell = (
            0.55 * np.sin(2 * np.pi * 440.0 * t) * np.exp(-t * 4.2)
            + 0.35 * np.sin(2 * np.pi * 880.0 * t) * np.exp(-t * 6.5)
            + 0.25 * np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 9.0)
        )
        self._sounds["bell"] = self._make_sound(bell, 0.22)

        # Firework (whistle + crackle pop)
        t = np.linspace(0, 0.28, int(sr * 0.28), endpoint=False)
        whistle = np.sin(2 * np.pi * np.cumsum(np.linspace(650, 1450, len(t))) / sr) * (t < 0.12) * np.exp(-t * 6)
        pop = (rng.uniform(-0.7, 0.7, len(t)) + np.sin(2 * np.pi * 120 * t)) * (t >= 0.10) * np.exp(-np.maximum(0, t - 0.10) * 18)
        self._sounds["firework"] = self._make_sound(whistle * 0.5 + pop, 0.20)

        # Pinata burst (festive confetti crunch + chime)
        t = np.linspace(0, 0.22, int(sr * 0.22), endpoint=False)
        crunch = rng.uniform(-0.6, 0.6, len(t)) * np.exp(-t * 20)
        sparkle = (np.sin(2 * np.pi * 987.77 * t) + 0.6 * np.sin(2 * np.pi * 1318.5 * t)) * np.exp(-t * 14)
        self._sounds["pinata"] = self._make_sound(crunch + sparkle * 0.7, 0.19)

        # Boss Roar
        t = np.linspace(0, 0.52, int(sr * 0.52), endpoint=False)
        env = np.minimum(t * 12, 1.0) * np.exp(-t * 3.0)
        f_r = np.linspace(135, 58, len(t))
        roar = (
            np.sin(2 * np.pi * np.cumsum(f_r) / sr)
            + 0.5 * np.sin(2 * np.pi * 110.0 * t)
            + 0.35 * rng.uniform(-0.5, 0.5, len(t))
        ) * env
        self._sounds["boss_roar"] = self._make_sound(roar, 0.25)
        self._sounds["boss"] = self._sounds["boss_roar"]

        # Guitar strum (wave call / contract)
        t = np.linspace(0, 0.35, int(sr * 0.35), endpoint=False)
        chord = sum(
            (0.32 * np.sin(2 * np.pi * f * t) + 0.14 * np.sin(4 * np.pi * f * t)) * np.exp(-np.maximum(0, t - i * 0.025) * 6.5) * (t >= i * 0.025)
            for i, f in enumerate((220.0, 261.63, 329.63, 415.30, 440.0))
        )
        self._sounds["guitar"] = self._make_sound(chord, 0.22)

    def _build_adaptive_music(self) -> None:
        """Synthesize 4 biome themes x 3 adaptive states (calm, tense, boss)."""
        sr = 22050
        rng = np.random.default_rng(77)

        # (biome_id, arp_24_steps, base_step_s, timbre)
        biome_specs = {
            0: (
                # Title & Map: Warm, relaxed Dia de los Muertos acoustic guitar
                [
                    261.63, 329.63, 392.00, 523.25, 392.00, 329.63,
                    220.00, 261.63, 329.63, 440.00, 329.63, 261.63,
                    174.61, 220.00, 261.63, 349.23, 261.63, 220.00,
                    196.00, 246.94, 293.66, 392.00, 293.66, 246.94,
                ],
                0.25,
                "guitar",
            ),
            1: (
                # Biome 1: Marigold Desert (A harmonic minor 6/8 son jarocho guitar)
                [
                    220.00, 261.63, 329.63, 440.00, 329.63, 261.63,
                    174.61, 220.00, 261.63, 349.23, 261.63, 220.00,
                    146.83, 220.00, 293.66, 349.23, 293.66, 220.00,
                    164.81, 207.65, 246.94, 329.63, 415.30, 329.63,
                ],
                0.22,
                "guitar",
            ),
            2: (
                # Biome 2: Panteon Night (E minor / Phrygian haunting music-box & organ)
                [
                    164.81, 196.00, 246.94, 329.63, 246.94, 196.00,
                    130.81, 164.81, 196.00, 261.63, 196.00, 164.81,
                    146.83, 174.61, 220.00, 293.66, 220.00, 174.61,
                    123.47, 155.56, 185.00, 246.94, 311.13, 246.94,
                ],
                0.24,
                "bell",
            ),
            3: (
                # Biome 3: Aztec Temples (D minor pentatonic / Dorian marimba & flute)
                [
                    146.83, 220.00, 261.63, 293.66, 261.63, 220.00,
                    174.61, 220.00, 261.63, 349.23, 261.63, 220.00,
                    196.00, 246.94, 293.66, 392.00, 293.66, 246.94,
                    130.81, 196.00, 261.63, 293.66, 261.63, 220.00,
                ],
                0.21,
                "marimba",
            ),
            4: (
                # Biome 4: Ciudad de los Muertos (G major festive mariachi fiesta)
                [
                    196.00, 246.94, 293.66, 392.00, 293.66, 246.94,
                    146.83, 220.00, 293.66, 369.99, 293.66, 220.00,
                    164.81, 246.94, 329.63, 392.00, 329.63, 246.94,
                    130.81, 196.00, 261.63, 329.63, 392.00, 293.66,
                ],
                0.20,
                "fiesta",
            ),
        }

        for biome_id, (arp, base_step, timbre) in biome_specs.items():
            states = ("calm",) if biome_id == 0 else ("calm", "tense", "boss")
            for state in states:
                step_s = base_step * (0.86 if state == "tense" else (0.84 if state == "boss" else 1.0))
                step_n = int(sr * step_s)
                t = np.linspace(0, step_s, step_n, endpoint=False)
                chunks = []
                for idx, f in enumerate(arp):
                    accent = 1.15 if (idx % 6 == 0 or idx % 6 == 3) else 0.85
                    if timbre == "guitar":
                        lead = (0.65 * np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * f * 2 * t) + 0.14 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 9.5)
                    elif timbre == "bell":
                        lead = (0.60 * np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.5 * t) + 0.15 * np.sin(2 * np.pi * f * 4 * t)) * np.exp(-t * 6.5)
                    elif timbre == "marimba":
                        lead = (0.75 * np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t)) * np.exp(-t * 12.0)
                    else:  # fiesta
                        lead = (0.58 * np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * f * 2 * t) + 0.18 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 8.0)

                    lead = lead * accent
                    bass = 0.28 * np.sin(2 * np.pi * (f * 0.5) * t) * np.exp(-t * 4.5) if (idx % 6 == 0) else 0.0

                    extra = 0.0
                    if state == "tense":
                        # Lightly stressful rhythmic shaker + off-beat pulse
                        shaker = rng.uniform(-0.12, 0.12, step_n) * np.exp(-t * 30) if (idx % 2 == 1) else 0.0
                        pulse = 0.18 * np.sin(2 * np.pi * (f * 1.5) * t) * np.exp(-t * 14.0) if (idx % 3 == 2) else 0.0
                        extra = shaker + pulse
                    elif state == "boss":
                        # Spectacular boss layer: punchy drums + octave brass/lead + shaker
                        drum = (np.sin(2 * np.pi * np.cumsum(np.linspace(145, 50, step_n)) / sr) * np.exp(-t * (13 if idx % 3 == 0 else 26))) if (idx % 2 == 0) else 0.0
                        shaker = rng.uniform(-0.14, 0.14, step_n) * np.exp(-t * 32) if (idx % 3 != 0) else 0.0
                        octave = (0.34 * np.sin(2 * np.pi * (f * 2.0) * t) + 0.16 * np.sin(2 * np.pi * (f * 3.0) * t)) * np.exp(-t * 7.5) if (idx % 3 == 0) else 0.0
                        extra = drum * 0.72 + shaker + octave

                    chunks.append(lead + bass + extra)

                vol = 0.055 if state == "calm" else (0.065 if state == "tense" else 0.075)
                self._music_tracks[(biome_id, state)] = self._make_sound(np.concatenate(chunks), vol)

    def set_sfx_volume(self, vol: float) -> None:
        self.sfx_volume = max(0.0, min(1.0, float(vol)))
        if not self.enabled:
            return
        for snd in self._sounds.values():
            try:
                snd.set_volume(self.sfx_volume)
            except Exception:
                pass

    def set_music_volume(self, vol: float) -> None:
        self.music_volume = max(0.0, min(1.0, float(vol)))
        if not self.enabled or self._music_channel is None:
            return
        try:
            self._music_channel.set_volume(self.music_volume)
        except Exception:
            pass
        if self.music_volume <= 0.001:
            if self._current_track is not None:
                self._music_channel.stop()
                self._current_track = None

    def update_music(self, boss_active: bool, biome: int = 0, tense: bool = False) -> None:
        if not self.enabled or self._music_channel is None:
            return
        if self.muted or not self.music_on or self.music_volume <= 0.001:
            if self._current_track is not None:
                self._music_channel.stop()
                self._current_track = None
            return
        try:
            self._music_channel.set_volume(self.music_volume)
        except Exception:
            pass
        b = max(0, min(4, int(biome)))
        state = "calm" if b == 0 else ("boss" if boss_active else ("tense" if tense else "calm"))
        desired = (b, state)
        if self._current_track != desired or not self._music_channel.get_busy():
            snd = self._music_tracks.get(desired)
            if snd is not None:
                try:
                    self._music_channel.play(snd, loops=-1)
                    self._current_track = desired
                except Exception:
                    pass

    def play(self, name: str) -> None:
        if not self.enabled or self.muted or self.sfx_volume <= 0.001:
            return
        snd = self._sounds.get(name)
        if snd is not None:
            try:
                snd.set_volume(self.sfx_volume)
                snd.play()
            except Exception:
                pass
