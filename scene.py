from manim import *
from voice import VoiceScene
import numpy as np


class MovingCoilGalvanometer(VoiceScene):
    voice = "en-IN-NeerjaNeural"

    # ---------- helpers ----------
    def say(self, text, *anims, rt=1.5):
        with self.voiceover(text) as tracker:
            if anims:
                self.play(*anims, run_time=min(rt, tracker.duration))

    def section(self, title, text):
        head = Text(title, font_size=36, color=YELLOW).to_edge(UP, buff=0.3)
        with self.voiceover(text) as tracker:
            old = list(self.mobjects)
            for m in old:
                m.clear_updaters()
            if old:
                self.play(*[FadeOut(m) for m in old], run_time=0.6)
            self.clear()
            self.play(FadeIn(head), run_time=0.6)

    def tex(self, s, pos, size=42, color=WHITE):
        m = MathTex(s, font_size=size, color=color)
        if m.width > 6:
            m.scale_to_fit_width(6)
        return m.move_to(pos)

    def label(self, s, pos, size=26, color=WHITE):
        return Text(s, font_size=size, color=color).move_to(pos)

    def into_page(self, pos, color=RED):
        c = Circle(radius=0.2, color=color)
        a = Line(UL, DR, color=color).scale(0.13)
        b = Line(UR, DL, color=color).scale(0.13)
        return VGroup(c, a, b).move_to(pos)

    def out_of_page(self, pos, color=RED):
        c = Circle(radius=0.2, color=color)
        d = Dot(radius=0.06, color=color)
        return VGroup(c, d).move_to(pos)

    def resistor(self, center, name, color=ORANGE):
        box = Rectangle(width=1.1, height=0.42, color=color).set_fill(BLACK, 1)
        box.move_to(center)
        txt = MathTex(name, font_size=30, color=color).move_to(center)
        return VGroup(box, txt)

    def meter(self, center):
        c = Circle(radius=0.42, color=BLUE).set_fill(BLACK, 1).move_to(center)
        t = MathTex("G", font_size=36, color=BLUE).move_to(center)
        return VGroup(c, t)

    def wire(self, *pts):
        m = VMobject(color=WHITE, stroke_width=3)
        m.set_points_as_corners([np.array([x, y, 0.0]) for x, y in pts])
        return m

    def problem(self, title, intro, lines, steps):
        self.section(title, intro)
        q = VGroup(*[Text(s, font_size=27) for s in lines])
        q.arrange(DOWN, buff=0.2).move_to(UP * 1.9)
        sol = VGroup(*[MathTex(s, font_size=38) for s, _, _ in steps])
        sol.arrange(DOWN, buff=0.4).move_to(DOWN * 1.35)
        self.say(steps[0][1], FadeIn(q), rt=1.5)
        for row, (_, _, spoken) in zip(sol, steps):
            self.say(spoken, Write(row), rt=2)
        self.say("Got it? Notice which idea unlocked the whole question.",
                 Create(SurroundingRectangle(sol[-1], color=GREEN, buff=0.12)))

    # ---------- video ----------
    def construct(self):
        self.intro()
        self.construction()
        self.forces()
        self.radial()
        self.balance()
        self.sensitivity()
        self.design()
        self.ammeter()
        self.voltmeter()
        self.half_deflection()
        self.problems()
        self.recap()

    def intro(self):
        title = Text("Moving Coil Galvanometer", font_size=48, color=YELLOW).to_edge(UP, buff=0.6)
        centre = DOWN * 1.8
        arc = Arc(radius=3, start_angle=PI / 6, angle=2 * PI / 3, arc_center=centre, color=BLUE)
        ticks = VGroup()
        for a in np.linspace(PI / 6, 5 * PI / 6, 11):
            d = np.array([np.cos(a), np.sin(a), 0])
            ticks.add(Line(centre + 2.8 * d, centre + 3 * d))
        needle = Line(centre, centre + 2.6 * UP, color=RED, stroke_width=6)
        needle.rotate(PI / 3, about_point=centre)
        hub = Dot(centre, radius=0.12)

        self.say("Hello! Today, we'll open up one of the most elegant instruments in physics.",
                 Write(title))
        self.say("It's the moving coil galvanometer, and it can sense really tiny currents.",
                 Create(arc), Create(ticks), Create(needle), FadeIn(hub))
        self.say("You pass a current through it, and a needle swings. Simple, right?",
                 Rotate(needle, -PI / 4, about_point=centre))
        self.say("But why does it swing? Why does it stop? And why is the scale evenly spaced?",
                 Rotate(needle, -PI / 8, about_point=centre))
        q = Text("Current  →  Torque  →  Deflection", font_size=34, color=GREEN).to_edge(DOWN, buff=0.6)
        self.say("Here's the whole story in one line. Current creates a torque, and torque creates a deflection.",
                 FadeIn(q))
        self.say("We'll build it step by step, and finish with some tough J E E Advanced level problems.")

    def construction(self):
        self.section("1. Construction", "First, let's build the instrument, one part at a time.")
        n = Rectangle(width=1.2, height=2.0, color=RED).set_fill(RED, 0.4).move_to([-2.4, -0.3, 0])
        s = Rectangle(width=1.2, height=2.0, color=BLUE).set_fill(BLUE, 0.4).move_to([2.4, -0.3, 0])
        nt = self.label("N", n.get_center(), 40)
        st = self.label("S", s.get_center(), 40)
        coil = VGroup(*[
            Rectangle(width=2.4 - 0.16 * i, height=2.4 - 0.16 * i, color=ORANGE).move_to([0, -0.3, 0])
            for i in range(3)
        ])
        core = Rectangle(width=1.3, height=1.7, color=GREY).set_fill(GREY, 0.5).move_to([0, -0.3, 0])
        strip = Line([0, 0.9, 0], [0, 2.5, 0], color=GOLD, stroke_width=5)
        cap = Line([-0.5, 2.5, 0], [0.5, 2.5, 0])
        mirror = Rectangle(width=0.4, height=0.3, color=WHITE).set_fill(WHITE, 0.8).move_to([0, 1.6, 0])
        spring = ParametricFunction(
            lambda t: np.array([0.22 * np.sin(10 * PI * t), -1.5 - 1.4 * t, 0]),
            t_range=[0, 1, 0.005], color=GREEN)

        def tag(text, pos, start, end):
            t = self.label(text, pos, 24)
            a = Arrow(start, end, buff=0.05, stroke_width=3,
                      max_tip_length_to_length_ratio=0.08, color=GREY_B)
            return VGroup(t, a)

        self.say("We start with a strong permanent magnet. Its pole faces are actually curved, and we'll see why soon.",
                 FadeIn(n), FadeIn(s), FadeIn(nt), FadeIn(st))
        lc = tag("Coil of N turns", [-4.7, -2.1, 0], [-3.4, -1.9, 0], [-1.15, -1.4, 0])
        self.say("Between the poles sits a light rectangular coil, with many turns of fine insulated copper wire.",
                 Create(coil), FadeIn(lc))
        lk = tag("Soft iron core", [4.8, -2.0, 0], [3.6, -1.95, 0], [0.5, -0.9, 0])
        self.say("Inside the coil, there's a soft iron cylinder. It stays fixed, while the coil turns around it.",
                 FadeIn(core), FadeIn(lk))
        ls = tag("Phosphor bronze strip", [4.6, 2.2, 0], [2.9, 2.2, 0], [0.1, 2.2, 0])
        self.say("The coil hangs from a thin strip of phosphor bronze. This strip also carries current into the coil.",
                 Create(strip), Create(cap), FadeIn(ls))
        lp = tag("Hair spring", [3.8, -3.1, 0], [2.8, -3.0, 0], [0.3, -2.5, 0])
        self.say("At the bottom, a fine spring completes the circuit, and also resists the twisting.",
                 Create(spring), FadeIn(lp))
        lm = tag("Small mirror", [-4.6, 1.6, 0], [-3.4, 1.6, 0], [-0.25, 1.6, 0])
        self.say("A tiny mirror, or a pointer, shows us how much the coil has turned.",
                 FadeIn(mirror), FadeIn(lm))

    def forces(self):
        self.section("2. Force and torque on the coil",
                     "Now, the principle. A current carrying loop in a magnetic field feels a torque.")
        cx, cy = -3.5, -0.2
        field = VGroup(*[
            Arrow([-6.4, y, 0], [-0.6, y, 0], buff=0, color=BLUE, stroke_width=2,
                  max_tip_length_to_length_ratio=0.04)
            for y in [-1.0, -0.2, 0.6]
        ])
        coil = Rectangle(width=2.6, height=3, color=ORANGE, stroke_width=6).move_to([cx, cy, 0])
        cur = VGroup(
            Arrow([cx - 1.6, cy - 0.7, 0], [cx - 1.6, cy + 0.7, 0], buff=0, color=YELLOW),
            Arrow([cx + 1.6, cy + 0.7, 0], [cx + 1.6, cy - 0.7, 0], buff=0, color=YELLOW),
            MathTex("I", color=YELLOW).move_to([cx - 2.0, cy + 0.3, 0]),
            MathTex("I", color=YELLOW).move_to([cx + 2.0, cy + 0.3, 0]),
        )
        bl = MathTex(r"\vec B", color=BLUE).move_to([-0.3, 1.0, 0])
        dims = VGroup(MathTex("b").move_to([cx, cy + 1.85, 0]),
                      MathTex("l").move_to([cx + 0.95, cy - 1.1, 0]))
        self.say("Take a uniform field pointing to the right, and place our coil with its plane along the field.",
                 Create(field), Create(coil), FadeIn(bl), FadeIn(dims))
        self.say("Let the current go up on the left side, and come down on the right side.",
                 FadeIn(cur))
        f1 = self.into_page([cx - 0.9, cy + 0.2, 0])
        f2 = self.out_of_page([cx + 0.9, cy + 0.2, 0])
        self.say("Use F equals I, L cross B. On the left side, the force goes into the screen.", FadeIn(f1))
        self.say("On the right side, it comes out of the screen. So the coil wants to rotate!", FadeIn(f2))
        e1 = self.tex(r"F = N I l B", [3.5, 2.0, 0])
        self.say("Each vertical side has length l, and there are N turns. So the force is N times I times l times B.",
                 Write(e1))
        e2 = self.tex(r"F_{top} = F_{bottom} = 0", [3.5, 1.0, 0], 36)
        self.say("And the top and bottom sides? Here the current is parallel to the field, so they feel no force.",
                 Write(e2))
        e3 = self.tex(r"\tau = F \times b = N I (lb) B = NIAB", [3.5, -0.1, 0], 38)
        self.say("These two equal and opposite forces form a couple. Force times the separation b gives the torque.",
                 Write(e3))
        e4 = self.tex(r"\vec\tau = \vec M \times \vec B,\quad M = NIA", [3.5, -1.3, 0], 38)
        e5 = self.tex(r"\tau = NIAB\sin\alpha", [3.5, -2.5, 0], 48, YELLOW)
        self.say("In general, we write torque as M cross B, where the magnetic moment M is N times I times A.",
                 Write(e4))
        self.say("Alpha is the angle between the area vector and the field. So torque is N I A B sine alpha.",
                 Write(e5))
        self.say("Careful! Alpha is measured from the normal to the coil, not from its plane. Many students slip here.",
                 Indicate(e5))
        self.say("Now see the problem. As the coil turns, alpha changes, so the torque changes too.")
        self.say("That would give us an ugly, uneven scale. So how do we fix it?", Flash(e5.get_right()))

    def radial(self):
        self.section("3. The radial magnetic field",
                     "The fix is beautiful. We make the magnetic field radial.")
        O = np.array([-3.0, -0.3, 0])

        def u(a):
            return np.array([np.cos(a), np.sin(a), 0])

        n = AnnularSector(inner_radius=1.7, outer_radius=2.3, angle=2 * PI / 3,
                          start_angle=2 * PI / 3, color=RED, fill_opacity=0.5).shift(O)
        s = AnnularSector(inner_radius=1.7, outer_radius=2.3, angle=2 * PI / 3,
                          start_angle=-PI / 3, color=BLUE, fill_opacity=0.5).shift(O)
        nt = self.label("N", O + 2.0 * LEFT, 32)
        st = self.label("S", O + 2.0 * RIGHT, 32)
        core = Circle(radius=1.0, color=GREY).set_fill(GREY, 0.3).move_to(O)
        lines = VGroup()
        for d in [-40, -20, 0, 20, 40]:
            a = d * DEGREES
            lines.add(Arrow(O + u(a), O + 1.7 * u(a), buff=0, color=BLUE_B, stroke_width=3))
            lines.add(Arrow(O + 1.7 * u(PI + a), O + u(PI + a), buff=0, color=BLUE_B, stroke_width=3))
        top = self.label("Top view", [-3.0, 2.3, 0], 24, GREY_B)
        self.say("Look from the top now. We cut the pole faces into curves, like parts of a cylinder.",
                 FadeIn(top), FadeIn(n), FadeIn(s), FadeIn(nt), FadeIn(st))
        self.say("Then we put the soft iron core in the middle. Iron has high permeability, so it pulls the field lines in.",
                 FadeIn(core))
        self.say("The lines cross the gap along the radius. That's a radial field, and it's also stronger.",
                 Create(lines), rt=3)

        th = ValueTracker(0)

        def make_coil():
            a = -th.get_value()
            p, q = O + 1.35 * u(a), O - 1.35 * u(a)
            normal = u(a + PI / 2)
            return VGroup(
                Line(q, p, color=ORANGE, stroke_width=6),
                self.into_page(p), self.out_of_page(q),
                Arrow(p, p - 0.8 * normal, buff=0.2, color=YELLOW),
                Arrow(q, q + 0.8 * normal, buff=0.2, color=YELLOW))

        coil = always_redraw(make_coil)
        self.say("Here's the coil seen from above. The two circles are its vertical sides, inside the gap.",
                 FadeIn(coil))
        self.say("Watch carefully as it rotates. The field at each side still lies in the plane of the coil.",
                 th.animate.set_value(40 * DEGREES), rt=4)
        self.say("So the force stays perpendicular to the coil, and the lever arm never shrinks.",
                 th.animate.set_value(-30 * DEGREES), rt=4)
        self.say("Come back to the middle. In every position, alpha is effectively ninety degrees.",
                 th.animate.set_value(20 * DEGREES), rt=3)
        e1 = self.tex(r"\alpha = 90^\circ \text{ always}", [3.5, 1.3, 0])
        e2 = self.tex(r"\tau_{def} = NIAB", [3.5, 0.0, 0], 54, YELLOW)
        self.say("Sine of ninety is one. No angle dependence at all.", Write(e1))
        self.say("So the deflecting torque is simply N times I times A times B. It depends only on the current.",
                 Write(e2))
        e3 = self.label("Valid only within the pole gap", [3.5, -1.3, 0], 26, GREY_B)
        self.say("Remember, this holds only while the coil sides stay within the curved pole region.",
                 FadeIn(e3))

    def balance(self):
        self.section("4. Equilibrium and linear scale",
                     "If this torque kept acting alone, the coil would just keep turning. What stops it?")
        t1 = self.tex(r"\tau_{restoring} = k\theta", [-3.3, 2.0, 0], 46, GREEN)
        self.say("The twisted strip and spring push back. This restoring torque is k times theta.", Write(t1))
        self.say("Here theta is the angle of twist, and k is the torsional constant, in newton metre per radian.",
                 Indicate(t1))
        t2 = self.tex(r"NIAB = k\theta", [-3.3, 0.8, 0], 48)
        self.say("As the coil turns, the restoring torque grows, till it matches the magnetic torque.",
                 Write(t2))
        t3 = self.tex(r"\theta = \left(\frac{NAB}{k}\right) I", [-3.3, -0.6, 0], 50, YELLOW)
        self.say("Solve for theta. It equals N A B divided by k, the whole thing times I.", Write(t3))
        ax = Axes(x_range=[0, 5, 1], y_range=[0, 5, 1], x_length=4.5, y_length=3.6,
                  tips=False).move_to([3.3, -0.2, 0])
        xl = MathTex("I", font_size=36).next_to(ax.x_axis, DOWN)
        yl = MathTex(r"\theta", font_size=36).next_to(ax.y_axis, LEFT)
        g = ax.plot(lambda x: 0.9 * x, x_range=[0, 5], color=YELLOW)
        self.say("Everything in that bracket is a constant. So theta is directly proportional to current.",
                 Create(ax), FadeIn(xl), FadeIn(yl), Create(g), rt=3)
        self.say("Double the current, double the deflection. That's why the scale is uniform. Lovely, isn't it?",
                 FadeIn(Dot(ax.c2p(2, 1.8), color=RED)), FadeIn(Dot(ax.c2p(4, 3.6), color=RED)))
        t4 = self.tex(r"I = G\theta,\quad G = \frac{k}{NAB}", [-3.3, -2.3, 0], 42)
        self.say("We can also write I equals G times theta, where G, the galvanometer constant, is k over N A B.",
                 Write(t4))
        self.say("Just be alert. In circuit questions, the letter G usually means the coil's resistance instead.",
                 Indicate(t4))

    def sensitivity(self):
        self.section("5. Sensitivity (a JEE favourite)",
                     "Now, a J E E favourite. How sensitive is our galvanometer?")
        a = self.tex(r"S_I = \frac{\theta}{I} = \frac{NAB}{k}", [-3.4, 1.7, 0], 48, YELLOW)
        b = self.tex(r"S_V = \frac{\theta}{V} = \frac{NAB}{kR}", [3.4, 1.7, 0], 48, GREEN)
        self.say("Current sensitivity is deflection per unit current. It's N A B over k.", Write(a))
        self.say("Voltage sensitivity is deflection per unit voltage. Since V equals I R, we divide by R too.",
                 Write(b))
        c = self.label("Increase N, A, B   |   decrease k", [0, 0.2, 0], 30)
        self.say("To get more current sensitivity, increase N, A or B, or decrease k.", FadeIn(c))
        self.say("But there are limits. Too many turns or too big an area makes the coil heavy and bulky.")
        d = self.tex(r"N \to 2N \;\Rightarrow\; R \to 2R", [0, -1.0, 0], 44, RED)
        self.say("Here's the classic trap. Double the number of turns with the same wire. What happens?",
                 Write(d))
        self.say("The wire becomes twice as long, so the coil resistance also doubles.", Indicate(d))
        e = self.tex(r"S_I \to 2S_I", [-3.4, -2.4, 0], 46, YELLOW)
        f = self.tex(r"S_V \to S_V \;\text{(unchanged)}", [3.4, -2.4, 0], 46, GREEN)
        self.say("Current sensitivity doubles.", Write(e))
        self.say("But voltage sensitivity has a two on top and a two below. It doesn't change at all!", Write(f))
        self.say("So a more current sensitive galvanometer isn't always more voltage sensitive.")

    def design(self):
        self.section("6. Why this design?",
                     "Examiners love the little design choices. So let's quickly see the reasons.")
        rows = VGroup(*[Text(s, font_size=30) for s in [
            "Phosphor bronze: small k, conducts, resists corrosion",
            "Soft iron core: radial and stronger field",
            "Aluminium frame: eddy current damping",
            "Radial field: uniform scale",
        ]]).arrange(DOWN, aligned_edge=LEFT, buff=0.7).move_to(DOWN * 0.3)
        self.say("Phosphor bronze has a small torsional constant, so even a tiny current gives a visible twist.",
                 FadeIn(rows[0]))
        self.say("It also conducts electricity, and it doesn't corrode easily.", Indicate(rows[0]))
        self.say("The soft iron core does two jobs. It makes the field radial, and makes it stronger.",
                 FadeIn(rows[1]))
        self.say("The coil is often wound on an aluminium frame. When it swings, the flux through the frame changes.",
                 FadeIn(rows[2]))
        self.say("Eddy currents appear, and by Lenz's law they oppose the motion. So the needle settles quickly.",
                 Indicate(rows[2]))
        self.say("Such a galvanometer is called dead beat. It doesn't keep oscillating.")
        self.say("And the radial field gives the uniform scale we just derived.", FadeIn(rows[3]))

    def ammeter(self):
        self.section("7. Conversion to ammeter",
                     "A galvanometer can only handle a tiny current. So how do we measure large ones?")
        w = VGroup(
            self.wire((-6.5, 0), (-5.4, 0), (-5.4, 1.1), (-1.6, 1.1), (-1.6, 0), (-0.5, 0)),
            self.wire((-5.4, 0), (-5.4, -1.1), (-1.6, -1.1), (-1.6, 0)))
        g = self.meter([-3.5, 1.1, 0])
        sh = self.resistor([-3.5, -1.1, 0], "S")
        cur = VGroup(self.tex("I", [-6.1, 0.35, 0], 38, YELLOW),
                     self.tex("I_g", [-4.6, 1.5, 0], 36, YELLOW),
                     self.tex("I - I_g", [-4.5, -1.55, 0], 36, YELLOW))
        self.say("We connect a small resistance, called a shunt, in parallel with the galvanometer.",
                 Create(w), FadeIn(g), FadeIn(sh))
        self.say("Let I g be the full scale current. The rest, I minus I g, takes the shunt route.",
                 FadeIn(cur))
        a = self.tex(r"I_g G = (I - I_g)\,S", [3.3, 1.6, 0])
        self.say("Parallel branches have the same voltage. So I g times G equals I minus I g, times S.", Write(a))
        b = self.tex(r"S = \frac{I_g G}{I - I_g}", [3.3, 0.2, 0], 50, YELLOW)
        self.say("Here G is the coil resistance. So S equals I g G, divided by I minus I g.", Write(b))
        c = self.tex(r"I = nI_g \Rightarrow S = \frac{G}{n-1}", [3.3, -1.3, 0])
        self.say("Want to increase the range n times? Then S is simply G over n minus one.", Write(c))
        d = self.tex(r"R_A = \frac{GS}{G+S}", [3.3, -2.8, 0])
        self.say("The ammeter's resistance is the parallel combination, which is very small.", Write(d))
        self.say("That's good, because an ammeter goes in series and shouldn't disturb the current. An ideal one has zero resistance.")

    def voltmeter(self):
        self.section("8. Conversion to voltmeter",
                     "What if we want to measure voltage instead?")
        w = self.wire((-6.4, 0), (-0.6, 0))
        g = self.meter([-4.6, 0, 0])
        r = self.resistor([-2.4, 0, 0], "R")
        ends = VGroup(Dot([-6.4, 0, 0]), Dot([-0.6, 0, 0]),
                      self.tex("V", [-3.5, -1.2, 0], 44, YELLOW),
                      self.tex(r"I_g \rightarrow", [-3.5, 0.8, 0], 38, YELLOW))
        self.say("This time, we connect a large resistance in series with the galvanometer.",
                 Create(w), FadeIn(g), FadeIn(r))
        self.say("At the maximum voltage V, the current must be exactly I g.", FadeIn(ends))
        a = self.tex(r"V = I_g (G + R)", [3.3, 1.6, 0])
        self.say("So V equals I g, times G plus R.", Write(a))
        b = self.tex(r"R = \frac{V}{I_g} - G", [3.3, 0.2, 0], 50, YELLOW)
        self.say("Which gives R equals V over I g, minus G.", Write(b))
        c = self.tex(r"V = nV_g \Rightarrow R = (n-1)G", [3.3, -1.3, 0])
        self.say("To increase the voltage range n times, add n minus one times G.", Write(c))
        self.say("A voltmeter goes in parallel, so it needs a high resistance. An ideal one draws no current.")

    def half_deflection(self):
        self.section("9. Half deflection method",
                     "But how do we find the galvanometer's own resistance? We use the half deflection method.")
        main = self.wire((-3.2, 1.2), (-6.2, 1.2), (-6.2, -1.2), (-3.2, -1.2))
        branch = self.wire((-3.2, 1.2), (-3.2, -1.2))
        shunt = self.wire((-3.2, 1.2), (-1.4, 1.2), (-1.4, -1.2), (-3.2, -1.2))
        g = self.meter([-3.2, 0, 0])
        r = self.resistor([-4.8, 1.2, 0], "R")
        s = self.resistor([-1.4, -0.2, 0], "S")
        bat = VGroup(
            Rectangle(width=0.3, height=0.3, stroke_width=0).set_fill(BLACK, 1).move_to([-4.6, -1.2, 0]),
            Line([-4.75, -1.65, 0], [-4.75, -0.75, 0]),
            Line([-4.45, -1.45, 0], [-4.45, -0.95, 0], stroke_width=8),
            MathTex("E", font_size=34).move_to([-4.6, -2.1, 0]))
        sw = VGroup(Dot([-1.4, 0.7, 0]), self.label("K", [-0.95, 0.7, 0], 28))
        self.say("A cell, a high resistance R, and the galvanometer are in series. We note the deflection theta.",
                 Create(main), Create(branch), FadeIn(r), FadeIn(g), FadeIn(bat))
        self.say("Then we close a key K, which connects a shunt S across the galvanometer.",
                 Create(shunt), FadeIn(s), FadeIn(sw))
        self.say("We adjust S until the deflection becomes exactly half.")
        a = self.tex(r"I_1 = \frac{E}{R+G}", [3.2, 1.7, 0])
        b = self.tex(r"\frac{I_1}{2} = \frac{E}{R+\frac{GS}{G+S}}\cdot\frac{S}{G+S}", [3.2, 0.1, 0], 40)
        c = self.tex(r"G = \frac{RS}{R-S}", [3.2, -1.6, 0], 52, YELLOW)
        d = self.tex(r"R \gg S \Rightarrow G \approx S", [3.2, -3.0, 0], 38)
        self.say("Before closing the key, the current is E divided by R plus G.", Write(a))
        self.say("Afterwards, only the fraction S over G plus S of the new total current passes through the coil.",
                 Write(b))
        self.say("Put them together, and you get G equals R S, divided by R minus S.", Write(c))
        self.say("If R is very large compared to S, then G is nearly equal to S.", Write(d))
        self.say("The figure of merit, current per division, then follows as I one divided by the number of divisions.")

    def problems(self):
        self.problem(
            "Problem 1: JEE Advanced 2018 type",
            "Time for the hard ones. Pause after each question, and try it yourself first.",
            ["N = 50,  A = 2 × 10⁻⁴ m²,  B = 0.02 T,  k = 10⁻⁴ N m/rad",
             "Full scale deflection 0.2 rad, coil resistance 50 Ω.",
             "Find the shunt needed for a 1 A ammeter."],
            [(r"I_g = \frac{k\theta}{NAB}",
              "Fifty turns, and a torsional constant given. We need the shunt for a one ampere ammeter.",
              "First find the full scale current. It's k theta divided by N A B."),
             (r"I_g = \frac{10^{-4}\times 0.2}{50\times 2\times10^{-4}\times 0.02} = 0.1\,\text{A}", "",
              "Substitute the values, and you get zero point one ampere."),
             (r"S = \frac{0.1\times 50}{1-0.1}", "",
              "Now use the shunt formula, with G as fifty ohms."),
             (r"S = \frac{50}{9} \approx 5.56\,\Omega", "",
              "So the shunt is about five point five six ohms.")])

        self.problem(
            "Problem 2: Charge pulse",
            "Next, a really good one. It mixes magnetism with rotational mechanics.",
            ["Coil: NAB = 2 × 10⁻⁴ (SI), k = 10⁻⁴ N m/rad, inertia J = 4 × 10⁻⁸ kg m²",
             "A charge Q = 2 mC passes in a very short time.",
             "Find the maximum deflection."],
            [(r"\int \tau\,dt = NAB\int i\,dt = NABQ = J\omega",
              "A charge passes through the coil almost instantly. How far will it swing?",
              "The pulse gives an angular impulse. N A B times Q equals J times omega, the initial angular speed."),
             (r"\tfrac12 J\omega^2 = \tfrac12 k\theta_{max}^2", "",
              "The coil hasn't moved yet during the pulse. After that, kinetic energy turns into spring energy."),
             (r"\theta_{max} = \frac{NABQ}{\sqrt{kJ}}", "",
              "So maximum theta is N A B Q, divided by the square root of k J."),
             (r"\theta_{max} = \frac{2\times10^{-4}\times 2\times10^{-3}}{2\times 10^{-6}} = 0.2\,\text{rad}", "",
              "Putting in the numbers gives zero point two radian. We've ignored damping here.")])

        self.problem(
            "Problem 3: Field is NOT radial",
            "Now let's break our favourite assumption.",
            ["The field is uniform, and the coil plane is initially parallel to it.",
             "Current I₁ gives 30°. Current I₂ gives 60°.",
             "Find I₂ / I₁."],
            [(r"\alpha = 90^\circ - \theta",
              "Suppose the field is uniform, not radial. Can we still say current is proportional to theta?",
              "No! After turning by theta, the angle between normal and field is ninety minus theta."),
             (r"NIAB\cos\theta = k\theta", "",
              "So the balance condition has a cos theta in it."),
             (r"I \propto \frac{\theta}{\cos\theta}", "",
              "That makes current proportional to theta over cos theta."),
             (r"\frac{I_2}{I_1} = 2\times\frac{\cos30^\circ}{\cos60^\circ} = 2\sqrt3 \approx 3.46", "",
              "The ratio is two root three, about three point four six. Not two!")])

        self.problem(
            "Problem 4: Sensitivity trap",
            "One last problem, on sensitivity.",
            ["The number of turns is increased by 50%.",
             "The coil resistance becomes double.",
             "How do the two sensitivities change?"],
            [(r"S_I \propto N,\qquad S_V \propto \frac{N}{R}",
              "Here the new wire is different, so resistance doesn't simply follow the number of turns.",
              "Current sensitivity depends on N, while voltage sensitivity depends on N over R."),
             (r"S_I' = 1.5\,S_I", "",
              "So current sensitivity rises by fifty percent."),
             (r"S_V' = \frac{1.5}{2}\,S_V = 0.75\,S_V", "",
              "But voltage sensitivity becomes one point five over two, which is zero point seven five."),
             (r"S_I:\ +50\%,\qquad S_V:\ -25\%", "",
              "One goes up by fifty percent, and the other falls by twenty five percent.")])

    def recap(self):
        self.section("Quick recap", "Great work! Let's put the whole thing together.")
        rows = VGroup(*[MathTex(s, font_size=42) for s in [
            r"\tau_{def} = NIAB \quad (\text{radial field})",
            r"NIAB = k\theta \;\Rightarrow\; \theta \propto I",
            r"S_I = \frac{NAB}{k},\qquad S_V = \frac{NAB}{kR}",
            r"S = \frac{I_g G}{I-I_g},\qquad R = \frac{V}{I_g}-G",
            r"G = \frac{RS}{R-S}",
        ]]).arrange(DOWN, buff=0.45).move_to(DOWN * 0.45)
        self.say("A radial field makes the deflecting torque N I A B, whatever the angle.", FadeIn(rows[0]))
        self.say("The spring balances it, so deflection is proportional to current.", FadeIn(rows[1]))
        self.say("Remember that resistance enters voltage sensitivity, but not current sensitivity.",
                 FadeIn(rows[2]))
        self.say("Small shunt in parallel for an ammeter. Large resistance in series for a voltmeter.",
                 FadeIn(rows[3]))
        self.say("And half deflection gives you the coil resistance.", FadeIn(rows[4]))
        self.say("Don't just memorise these. Can you derive each one on a blank page? Try it tonight. All the best!")
