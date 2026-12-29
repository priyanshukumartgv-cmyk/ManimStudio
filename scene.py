from manim import *
from voice import VoiceScene
import numpy as np
import os
import tempfile
import wave

A, K, W = 0.8, PI / 2, PI          # drawing amplitude, wave number, angular frequency


def make_sound(name, signal, rate=44100):
    """Save a mono signal (values between -1 and 1) as a wav file."""
    path = os.path.join(tempfile.gettempdir(), f"sw_{name}.wav")
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes((np.clip(signal, -1, 1) * 32767).astype(np.int16).tobytes())
    return path


def t_axis(seconds):
    return np.linspace(0, seconds, int(44100 * seconds), endpoint=False)


def sound_effects():
    t = t_axis(1.2)     # string pluck
    pluck = sum(np.sin(2 * PI * 196 * n * t) / n for n in range(1, 6)) * np.exp(-4 * t) * 0.4
    t = t_axis(0.5)     # whoosh for a new section
    noise = np.convolve(np.random.default_rng(1).uniform(-1, 1, t.size), np.ones(30) / 30, "same")
    whoosh = noise * np.sin(PI * t / 0.5) ** 2 * 2
    t = t_axis(0.35)    # soft chime when an equation forms
    chime = (np.sin(2 * PI * 880 * t) + 0.5 * np.sin(2 * PI * 1320 * t)) * np.exp(-10 * t) * 0.4
    return {k: make_sound(k, v) for k, v in [("pluck", pluck), ("whoosh", whoosh), ("chime", chime)]}


class StringWaveEnergy(VoiceScene):
    voice = "en-IN-NeerjaNeural"

    # ---------- helpers ----------
    def sfx(self, name, gain=-12):
        self.add_sound(self.sounds[name], gain=gain)

    def say(self, text, *anims, sound=None):
        """Animations are stretched to stay in step with the narration."""
        with self.voiceover(text) as tracker:
            if anims:
                if sound:
                    self.sfx(sound)
                self.play(*anims, run_time=0.9 * tracker.duration)

    def morph(self, text, source, target):
        """Grow a new equation out of an earlier one, in step with the voice."""
        self.say(text, TransformFromCopy(source, target), sound="chime")

    def flow(self, text, clock):
        """Keep the wave moving for as long as the narration lasts."""
        with self.voiceover(text) as tracker:
            d = tracker.duration
            self.play(clock.animate.increment_value(d), run_time=d, rate_func=linear)

    def section(self, title, text):
        head = Text(title, font_size=34, color=YELLOW).to_edge(UP, buff=0.3)
        with self.voiceover(text):
            old = list(self.mobjects)
            for m in old:
                m.clear_updaters()
            self.sfx("whoosh", -16)
            anims = [FadeOut(m) for m in old if m is not self.head]
            anims.append(ReplacementTransform(self.head, head) if self.head else FadeIn(head))
            self.play(*anims, run_time=1)
            self.clear()
            self.add(head)
            self.head = head

    def tex(self, s, pos, size=40, color=WHITE, width=12):
        m = MathTex(s, font_size=size, color=color)
        if m.width > width:
            m.scale_to_fit_width(width)
        return m.move_to(pos)

    def label(self, s, pos, size=26, color=WHITE):
        return Text(s, font_size=size, color=color).move_to(pos)

    def wave(self, clock, y0, color=WHITE):
        return always_redraw(lambda: ParametricFunction(
            lambda x: np.array([x, y0 + A * np.sin(W * clock.get_value() - K * x), 0]),
            t_range=[-6, 6, 0.05], color=color, stroke_width=5))

    def particle(self, clock, x, y0, color=YELLOW):
        return always_redraw(lambda: Dot(
            [x, y0 + A * np.sin(W * clock.get_value() - K * x), 0], radius=0.11, color=color))

    # ---------- video ----------
    def construct(self):
        self.sounds = sound_effects()
        self.head = None
        self.intro()
        self.basics()
        self.force()
        self.power()
        self.average()
        self.energy_density()
        self.dependence()
        self.problems()
        self.interference()
        self.recap()

    def intro(self):
        clock = ValueTracker(0)
        title = Text("Energy in Waves on a String", font_size=44, color=YELLOW).to_edge(UP, buff=0.6)
        self.head = title
        string = Line([-6, -0.3, 0], [6, -0.3, 0], stroke_width=5)
        shape = ParametricFunction(lambda x: np.array([x, -0.3 + A * np.sin(-K * x), 0]),
                                   t_range=[-6, 6, 0.05], stroke_width=5)
        self.say("Hello! Flick one end of a rope, and the other end jumps a moment later.",
                 Write(title), Create(string))
        self.say("The flat string takes the shape of a wave.", Transform(string, shape), sound="pluck")
        self.remove(string)
        self.add(self.wave(clock, -0.3), self.particle(clock, 0, -0.3))
        self.flow("Watch the yellow dot. It only moves up and down. It never travels along the string.", clock)
        self.flow("Yet something does travel to the right. That something is energy.", clock)
        self.flow("So how much energy crosses a point every second? Let's find out.", clock)

    def basics(self):
        self.section("1. Quick revision", "First, two results you already know.")
        a = self.tex(r"y = A\sin\omega\left(t - \frac{x}{v}\right)", [0, 1.5, 0], 48)
        b = self.tex(r"v = \sqrt{\frac{F}{\mu}}", [0, -0.2, 0], 48, YELLOW)
        c = self.tex(r"\omega = 2\pi\nu,\qquad \mu = \text{mass per unit length}", [0, -2.0, 0], 36)
        self.say("A sine wave moving in the positive x direction is y equals A sine omega, into t minus x over v.",
                 Write(a))
        self.say("Its speed is the square root of tension F over mass per unit length, mu.", Write(b))
        self.say("Omega is two pi times the frequency. Keep these three ready.", FadeIn(c))

    def force(self):
        self.section("2. Who does the work?",
                     "Cut the string, in your mind, at one point P.")
        curve = ParametricFunction(
            lambda x: np.array([x, -0.8 + 1.4 * np.sin(0.55 * (x + 4)), 0]),
            t_range=[-5, 1, 0.05], color=WHITE)
        x0 = -2.6
        p = np.array([x0, -0.8 + 1.4 * np.sin(0.55 * (x0 + 4)), 0])
        slope = 1.4 * 0.55 * np.cos(0.55 * (x0 + 4))
        u = np.array([1, slope, 0]) / np.sqrt(1 + slope ** 2)
        dot = Dot(p, color=YELLOW)
        f = Arrow(p, p - 2 * u, buff=0, color=RED)
        fy = Arrow(p, p + DOWN * 2 * u[1], buff=0, color=GREEN)
        self.say("The part on the left pulls the part on the right, along the tangent, with tension F.",
                 Create(curve), FadeIn(dot), FadeIn(self.label("P", p + 0.4 * UP)),
                 GrowArrow(f), FadeIn(self.tex("F", p - 2.3 * u, 36, RED)))
        self.say("The string particle at P moves only along y. So only the y component of this force does work.",
                 GrowArrow(fy), FadeIn(self.tex("F_y", p + DOWN * 2.1 * u[1] + 0.45 * RIGHT, 34, GREEN)))
        e = self.tex(r"F_y = -F\sin\theta \approx -F\tan\theta = -F\frac{\partial y}{\partial x}",
                     [2.8, 1.8, 0], 36, width=7)
        self.say("For small slopes, sine theta is nearly tan theta. And tan theta is the slope of the string.",
                 Write(e))
        g = self.tex(r"P = F_y\,v_y = -F\,\frac{\partial y}{\partial x}\,\frac{\partial y}{\partial t}",
                     [2.8, -2.6, 0], 40, YELLOW, width=7)
        self.say("Power is force times velocity. Here, velocity means the particle's velocity, not the wave's.",
                 Write(g))

    def power(self):
        self.section("3. Instantaneous power", "Now just differentiate the wave equation.")
        wave_eq = self.tex(r"y = A\sin\omega(t - x/v)", [0, 2.1, 0], 40)
        slope = self.tex(r"\frac{\partial y}{\partial x} = -\frac{\omega}{v}A\cos\omega(t - x/v)",
                         [-3.4, 0.3, 0], 36, width=6.4)
        vel = self.tex(r"\frac{\partial y}{\partial t} = \omega A\cos\omega(t - x/v)",
                       [3.4, 0.3, 0], 36, width=6.4)
        power = self.tex(r"P = \frac{\omega^2 A^2 F}{v}\cos^2\omega(t - x/v)", [0, -1.8, 0], 48, YELLOW)
        self.say("Start with the wave equation.", Write(wave_eq))
        self.morph("Differentiate with respect to x. The slope is minus omega over v, times A cos.",
                   wave_eq, slope)
        self.morph("Differentiate with respect to time. The particle velocity is omega A cos.", wave_eq, vel)
        self.morph("Multiply the two with minus F. The minus signs cancel.", VGroup(slope, vel), power)
        self.say("Cos squared is never negative. So energy always flows forward, never backward.")

    def average(self):
        self.section("4. Average power", "The power keeps changing. So we need its average.")
        ax = Axes(x_range=[0, 2, 0.5], y_range=[0, 1.2, 0.5], x_length=9, y_length=2.6,
                  tips=False).move_to([0, 0.7, 0])
        g = ax.plot(lambda t: np.cos(2 * PI * t) ** 2, color=YELLOW)
        half = DashedLine(ax.c2p(0, 0.5), ax.c2p(2, 0.5), color=GREEN)
        self.say("Here is cos squared against time, over two periods.", Create(ax), Create(g))
        self.say("It swings between zero and one. The peaks above half exactly fill the dips below. "
                 "So the average is one half.", Create(half))
        a = self.tex(r"P_{av} = \frac{1}{2}\frac{\omega^2A^2F}{v} = \frac{1}{2}\mu v\,\omega^2A^2",
                     [0, -1.6, 0], 44)
        b = self.tex(r"P_{av} = 2\pi^2\mu v A^2\nu^2", [0, -3.0, 0], 50, YELLOW)
        self.say("Using F equals mu v squared, we get half mu v, omega squared A squared.", Write(a))
        self.morph("In terms of frequency, it is two pi squared, mu v, A squared nu squared.", a, b)

    def energy_density(self):
        self.section("5. Where is the energy stored?",
                     "Let's go a little deeper. A moving string has kinetic and potential energy.")
        clock = ValueTracker(0)
        y0, base = 1.2, -2.0
        density = always_redraw(lambda: ParametricFunction(
            lambda x: np.array([x, base + 1.0 * np.cos(W * clock.get_value() - K * x) ** 2, 0]),
            t_range=[-6, 6, 0.05], color=ORANGE, stroke_width=4))
        self.add(self.wave(clock, y0), density, Line([-6, base, 0], [6, base, 0], color=GREY))
        self.play(FadeIn(self.label("energy per unit length", [0, -2.5, 0], 24, ORANGE)))
        self.flow("The white curve is the string. The orange curve shows energy per unit length.", clock)
        self.flow("Energy is largest where the string crosses the middle line. "
                  "There it moves fastest, and is also stretched the most.", clock)
        self.flow("At a crest, the particle is momentarily at rest, and the string is flat. So energy there is zero.",
                  clock)
        self.flow("Notice the energy lumps moving forward with the wave.", clock)
        self.section("6. Energy density", "Let's write this mathematically.")
        a = self.tex(r"\frac{dK}{dx} = \frac12\mu\left(\frac{\partial y}{\partial t}\right)^2", [-3.3, 1.7, 0])
        b = self.tex(r"\frac{dU}{dx} = \frac12 F\left(\frac{\partial y}{\partial x}\right)^2", [3.3, 1.7, 0])
        c = self.tex(r"\frac{dK}{dx} = \frac{dU}{dx} = \frac12\mu\omega^2A^2\cos^2\omega(t-x/v)",
                     [0, 0.1, 0], 40, GREEN)
        d = self.tex(r"u_{av} = \frac12\mu\omega^2A^2 \quad\Rightarrow\quad P_{av} = u_{av}\,v",
                     [0, -1.6, 0], 44, YELLOW)
        self.say("Kinetic energy per unit length is half mu, into particle velocity squared.", Write(a))
        self.say("Potential energy comes from stretching. It is half F, into slope squared.", Write(b))
        self.morph("Since F is mu v squared, the two are equal at every point, at every instant.",
                   VGroup(a, b), c)
        self.morph("Average energy per unit length, times wave speed, gives the average power.", c, d)
        self.say("Careful! In simple harmonic motion, kinetic is maximum when potential is minimum. "
                 "In a travelling wave, both peak together.", Indicate(c))

    def dependence(self):
        self.section("7. What does power depend on?", "This is what exams love to ask.")
        rows = VGroup(*[MathTex(s, font_size=44) for s in [
            r"P_{av}\propto A^2", r"P_{av}\propto \nu^2", r"P_{av}\propto \sqrt{\mu F}"]])
        rows.arrange(DOWN, buff=0.7)
        self.say("Double the amplitude, and power becomes four times.", Write(rows[0]))
        self.say("Double the frequency, and power again becomes four times.", Write(rows[1]))
        self.say("Mu times v equals root mu F. So for fixed amplitude and frequency, "
                 "power grows as the square root of tension.", Write(rows[2]))

    def problem(self, title, lines, steps):
        self.section(title, "Pause the video, and try this yourself first.")
        q = VGroup(*[Text(s, font_size=28) for s in lines]).arrange(DOWN, buff=0.2).move_to(UP * 1.9)
        self.say("Here is the question.", FadeIn(q))
        prev = q
        for i, (s, spoken) in enumerate(steps):
            row = self.tex(s, [0, 0.2 - 1.2 * i, 0], 40)
            self.morph(spoken, prev, row)
            prev = row

    def problems(self):
        self.problem("Problem 1: Find the power",
                     ["Tension 10 N, mass per unit length 0.1 kg/m",
                      "Amplitude 2 mm, frequency 50 Hz. Find the average power."],
                     [(r"v = \sqrt{10/0.1} = 10\ \text{m/s}", "First, the wave speed is ten metres per second."),
                      (r"P_{av} = 2\pi^2(0.1)(10)(0.002)^2(50)^2", "Substitute in S I units."),
                      (r"P_{av} \approx 0.20\ \text{W}", "The answer is about zero point two watt.")])
        self.problem("Problem 2: Change the amplitude",
                     ["A wave carries 0.20 W at amplitude 2.0 mm.",
                      "Find the power at 3.0 mm, other things unchanged."],
                     [(r"\frac{P_2}{P_1} = \left(\frac{A_2}{A_1}\right)^2 = 2.25",
                       "Power goes as amplitude squared. So the ratio is two point two five."),
                      (r"P_2 = 0.45\ \text{W}", "So the new power is zero point four five watt.")])
        self.problem("Problem 3: Energy in one wavelength",
                     ["For the wave in Problem 1,",
                      "how much energy is contained in one wavelength?"],
                     [(r"E_\lambda = u_{av}\lambda = P_{av}T",
                       "In one time period, exactly one wavelength passes a point."),
                      (r"T = 1/50 = 0.02\ \text{s}", "The time period is zero point zero two second."),
                      (r"E_\lambda \approx 3.9\times10^{-3}\ \text{J}", "That is about three point nine millijoule.")])

    def interference(self):
        self.section("Bonus: Energy and interference",
                     "What if two waves of the same frequency travel together, with phase difference delta?")
        a = self.tex(r"A^2 = A_1^2 + A_2^2 + 2A_1A_2\cos\delta", [0, 1.5, 0], 46)
        b = self.tex(r"A_1=A_2=a:\quad \delta = 0 \Rightarrow P = 4P_0", [0, -0.2, 0], 40, GREEN)
        c = self.tex(r"\delta = \pi \Rightarrow P = 0", [0, -1.5, 0], 40, RED)
        self.say("By superposition, the resultant amplitude follows this rule. Power goes as its square.", Write(a))
        self.say("Two equal waves in phase carry four times the power of one wave, not two.", Write(b))
        self.say("In opposite phase, they cancel, and no power flows.", Write(c))
        self.say("Energy is still conserved. The sources themselves supply more, or less, power accordingly.")

    def recap(self):
        self.section("Quick recap", "Let's put it all together.")
        rows = VGroup(*[MathTex(s, font_size=42) for s in [
            r"P = -F\,\frac{\partial y}{\partial x}\,\frac{\partial y}{\partial t}",
            r"P_{av} = \tfrac12\mu v\omega^2A^2 = 2\pi^2\mu vA^2\nu^2",
            r"dK = dU \quad (\text{travelling wave})",
            r"P_{av} = u_{av}\,v",
        ]]).arrange(DOWN, buff=0.55).move_to(DOWN * 0.3)
        spoken = ["Power is the transverse force times particle velocity.",
                  "Average power goes as amplitude squared, and frequency squared.",
                  "Kinetic and potential energy densities are equal.",
                  "And power is energy density times wave speed."]
        for row, s in zip(rows, spoken):
            self.say(s, FadeIn(row))
        self.say("Can you derive the average power on a blank page? Try it tonight. All the best!")
