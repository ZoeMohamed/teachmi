import manimgx as m

BG = "#101B2C"
INK = "#F1F5F9"
MUTED = "#91A6BD"
TEAL = "#52E0CB"
BLUE = "#78B5FF"
GRID = "#22354C"
DURATION = 15
PARAMETER = 1.5
LOCALE = "en"


def label(text, x, y, size=25, color=INK):
    return m.Text(text, font_size=size, color=color).move_to([x, y, 0])


class Derivatives(m.Scene):
    def construct(self):
        self.camera.background_color = BG
        plane = m.NumberPlane(
            x_range=[-4, 4, 1], y_range=[-1, 5, 1],
            x_length=7.65, y_length=5.55,
            background_line_style={"stroke_color": GRID, "stroke_width": 1.25, "stroke_opacity": 1},
            axis_config={"stroke_color": MUTED, "stroke_width": 1.55, "include_tip": True},
        ).move_to([2.35, -0.22, 0])
        formula = m.MathTex("f(x) = x^2", font_size=48, color=INK).move_to([-4.55, 0.55, 0])
        derivative = m.MathTex("f'(x) = 2x", font_size=38, color=TEAL).move_to([-4.63, -0.47, 0])
        note = "Kemiringan garis singgung" if LOCALE == "id" else "Slope of the tangent"
        curve = plane.plot(lambda x: x*x, x_range=[-2.18, 2.18], color=BLUE, stroke_width=5)
        point = m.ValueTracker(PARAMETER)
        tangent = m.always_redraw(lambda: m.Line(
            plane.c2p(point.get_value()-0.9, point.get_value()**2 - 1.8*point.get_value()),
            plane.c2p(point.get_value()+0.9, point.get_value()**2 + 1.8*point.get_value()),
            color=TEAL, stroke_width=5,
        ))
        dot = m.always_redraw(lambda: m.Dot(plane.c2p(point.get_value(), point.get_value()**2), color=INK))
        tick_labels = [label(str(i), *plane.c2p(i,-0.27)[:2], 16, MUTED) for i in [-3, -2, -1, 1, 2, 3]]
        self.add(plane, *tick_labels, label("x", 6.34, -2.37, 20, MUTED), label("y", 2.64, 2.78, 20, MUTED),
                 label("TURUNAN" if LOCALE == "id" else "DIFFERENTIAL CALCULUS", -4.59, 1.55, 17, BLUE), formula)
        self.play(m.Create(curve), run_time=2)
        self.play(m.FadeIn(tangent), m.FadeIn(dot), m.FadeIn(derivative), m.FadeIn(label(note, -4.63, -1.18, 19, MUTED)), run_time=2)
        self.play(point.animate.set_value(-0.9), run_time=DURATION * 0.25)
        self.play(point.animate.set_value(PARAMETER), run_time=DURATION * 0.35)
        self.wait(DURATION * 0.4 - 4)


class Pythagorean(m.Scene):
    def construct(self):
        self.camera.background_color = BG
        scale = PARAMETER / 1.5
        a, b, c = [1, -1.04, 0], [1 + 2.16*scale, -1.04, 0], [1, -1.04 + 1.62*scale, 0]
        bottom = [a[0], a[1]-2.16*scale, 0]
        left = [a[0]-1.62*scale, a[1], 0]
        def shape(points, color):
            return m.Polygon(*points, color=color, stroke_width=3, fill_color=color, fill_opacity=0.20)
        triangle = shape((a,b,c), INK)
        squares = [
            shape((a,b,[b[0],bottom[1],0],bottom), BLUE),
            shape((a,c,[left[0],c[1],0],left), TEAL),
            shape((b,c,[c[0]+1.62*scale,c[1]+2.16*scale,0],[b[0]+1.62*scale,b[1]+2.16*scale,0]), "#A9A4FF"),
        ]
        self.add(label("GEOMETRI" if LOCALE == "id" else "GEOMETRY", -4.15, 1.55, 18, BLUE),
                 m.MathTex("a^2 + b^2 = c^2", font_size=43, color=INK).move_to([-4.08, 0.55, 0]))
        self.play(m.Create(triangle), run_time=2)
        for square, symbol in zip(squares, ["a^2", "b^2", "c^2"]):
            self.play(m.FadeIn(square), m.FadeIn(m.MathTex(symbol, font_size=34, color=INK).move_to(square.get_center())), run_time=DURATION * 0.16)
        self.wait(DURATION * 0.52 - 2)


class Vectors(m.ThreeDScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(phi=65*m.DEGREES, theta=-48*m.DEGREES)
        self.begin_ambient_camera_rotation(rate=0.17)
        axes = m.ThreeDAxes(x_range=[-2,2,1], y_range=[-2,2,1], z_range=[-2,2,1],
                            x_length=5.5, y_length=5.5, z_length=5.5,
                            axis_config={"stroke_color": MUTED})
        cube = m.Cube(side_length=PARAMETER*1.36, fill_color=BLUE, fill_opacity=0.2, stroke_color=BLUE, stroke_width=2)
        edge = PARAMETER * 0.68
        diagonal = m.Line([-edge,-edge,-edge], [edge,edge,edge], color=TEAL, stroke_width=7)
        tip = m.Dot3D([edge,edge,edge], radius=0.13, color=TEAL)
        title = label("VEKTOR 3D" if LOCALE == "id" else "3D VECTORS", -4.9, 2.75, 25, BLUE)
        vector = m.MathTex(r"\vec{v} = (a, a, a)", font_size=35, color=INK).move_to([-4.9, 1.92, 0])
        self.add_fixed_in_frame_mobjects(title, vector)
        self.add(axes)
        self.play(m.FadeIn(cube), run_time=2)
        self.play(m.Create(diagonal), m.FadeIn(tip), run_time=2)
        self.wait(DURATION - 4)
