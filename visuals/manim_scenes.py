"""Manim Community scenes for karthik569/crypto-labs.

Uses Pango `Text` (no LaTeX installation required!).

Render examples (from repo root):
    manim -qm visuals/manim_scenes.py Sha256Avalanche
    manim -qm visuals/manim_scenes.py DiffieHellmanScene
    manim -qm visuals/manim_scenes.py MerkleProofScene
"""

import hashlib

from manim import (
    DOWN,
    GOLD_C,
    GREEN_C,
    LEFT,
    RED_C,
    RIGHT,
    UP,
    WHITE,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    RoundedRectangle,
    Scene,
    Square,
    Text,
    VGroup,
    Write,
    config,
)

BG_COLOR = "#0B1020"
PANEL_COLOR = "#131B33"
MUTED = "#93A4C7"
CYAN = "#58C4DD"
PURPLE = "#B388FF"

config.background_color = BG_COLOR


def _bits(data: bytes) -> list[int]:
    digest = hashlib.sha256(data).digest()
    return [(byte >> (7 - b)) & 1 for byte in digest for b in range(8)]


class Sha256Avalanche(Scene):
    """Lab 1: Flipping 1 character flips ~50% of SHA-256 bits."""

    def construct(self) -> None:
        title = Text("SHA-256 Avalanche Effect", font_size=40, color=CYAN, weight="BOLD")
        title.to_edge(UP, buff=0.45)
        self.play(Write(title))

        msg1 = Text('Message A: "Attack at dawn"', font_size=26, color=WHITE)
        msg1.next_to(title, DOWN, buff=0.35)
        self.play(FadeIn(msg1, shift=DOWN * 0.2))

        b1 = _bits(b"Attack at dawn")
        b2 = _bits(b"Attack at dawN")
        flipped_count = sum(x != y for x, y in zip(b1, b2))

        cells = VGroup()
        for i, bit in enumerate(b1):
            sq = Square(side_length=0.23)
            sq.set_stroke(color="#28365F", width=1)
            sq.set_fill("#36508A" if bit else "#1B2848", opacity=1.0)
            cells.add(sq)
        cells.arrange_in_grid(rows=16, cols=16, buff=0.05)
        cells.next_to(msg1, DOWN, buff=0.4)

        self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in cells], lag_ratio=0.004), run_time=1.8)
        self.wait(0.6)

        # Flip last character
        msg2 = Text('Message B: "Attack at dawN"  (1 char changed)', font_size=26, color=GOLD_C)
        msg2.move_to(msg1)
        self.play(FadeOut(msg1), FadeIn(msg2), run_time=0.5)

        anims = []
        for sq, x, y in zip(cells, b1, b2):
            if x != y:
                anims.append(sq.animate.set_fill(GOLD_C, opacity=1.0).set_stroke(GOLD_C, width=1.5))
            else:
                anims.append(sq.animate.set_fill("#263A66" if y else "#141D36", opacity=0.9))
        self.play(*anims, run_time=1.4)

        stat = Text(
            f"Bits flipped: {flipped_count} / 256 ({flipped_count / 256:.1%})",
            font_size=28,
            color=GOLD_C,
            weight="BOLD",
        )
        stat.to_edge(DOWN, buff=0.45)
        self.play(Write(stat))
        self.wait(2.0)


class DiffieHellmanScene(Scene):
    """Lab 5: Alice & Bob derive the same secret over a public channel."""

    def construct(self) -> None:
        title = Text("Diffie-Hellman Key Exchange", font_size=38, color=CYAN, weight="BOLD")
        title.to_edge(UP, buff=0.4)
        params = Text("Public parameters:  p = 23,  g = 5", font_size=22, color=MUTED)
        params.next_to(title, DOWN, buff=0.2)
        self.play(Write(title), FadeIn(params))

        alice_box = RoundedRectangle(width=3.5, height=3.8, corner_radius=0.2, color=CYAN, fill_color=PANEL_COLOR, fill_opacity=1)
        alice_box.shift(LEFT * 4.4 + DOWN * 0.4)
        bob_box = RoundedRectangle(width=3.5, height=3.8, corner_radius=0.2, color=PURPLE, fill_color=PANEL_COLOR, fill_opacity=1)
        bob_box.shift(RIGHT * 4.4 + DOWN * 0.4)

        alice_lbl = Text("ALICE", font_size=24, color=CYAN, weight="BOLD").next_to(alice_box.get_top(), DOWN, buff=0.25)
        bob_lbl = Text("BOB", font_size=24, color=PURPLE, weight="BOLD").next_to(bob_box.get_top(), DOWN, buff=0.25)

        sep = DashedLine(alice_box.get_right(), bob_box.get_left(), color="#3B4D7A", dash_length=0.15)
        eve_lbl = Text("Public Channel\n(Eve watches)", font_size=18, color=GOLD_C).next_to(sep, UP, buff=0.25)

        self.play(Create(alice_box), Create(bob_box), Write(alice_lbl), Write(bob_lbl), Create(sep), FadeIn(eve_lbl))

        a_priv = Text("secret a = 6", font_size=20, color=RED_C).next_to(alice_lbl, DOWN, buff=0.35)
        b_priv = Text("secret b = 15", font_size=20, color=RED_C).next_to(bob_lbl, DOWN, buff=0.35)
        self.play(FadeIn(a_priv), FadeIn(b_priv))

        a_pub = Text("A = 5^6 mod 23 = 8", font_size=18, color=CYAN).next_to(a_priv, DOWN, buff=0.35)
        b_pub = Text("B = 5^15 mod 23 = 19", font_size=18, color=PURPLE).next_to(b_priv, DOWN, buff=0.35)
        self.play(FadeIn(a_pub), FadeIn(b_pub))

        # Exchange packets across the channel
        pkt_a = VGroup(
            RoundedRectangle(width=1.4, height=0.55, corner_radius=0.1, color=CYAN, fill_color=BG_COLOR, fill_opacity=1),
            Text("A = 8", font_size=18, color=CYAN, weight="BOLD"),
        )
        pkt_a.move_to(alice_box.get_right() + UP * 0.45)

        pkt_b = VGroup(
            RoundedRectangle(width=1.4, height=0.55, corner_radius=0.1, color=PURPLE, fill_color=BG_COLOR, fill_opacity=1),
            Text("B = 19", font_size=18, color=PURPLE, weight="BOLD"),
        )
        pkt_b.move_to(bob_box.get_left() + DOWN * 0.45)

        self.play(FadeIn(pkt_a), FadeIn(pkt_b))
        self.play(
            pkt_a.animate.move_to(bob_box.get_left() + UP * 0.45),
            pkt_b.animate.move_to(alice_box.get_right() + DOWN * 0.45),
            run_time=1.8,
        )

        a_sec = Text("19^6 mod 23 = 2", font_size=20, color=GREEN_C, weight="BOLD").next_to(a_pub, DOWN, buff=0.45)
        b_sec = Text("8^15 mod 23 = 2", font_size=20, color=GREEN_C, weight="BOLD").next_to(b_pub, DOWN, buff=0.45)
        self.play(Write(a_sec), Write(b_sec), FadeOut(pkt_a), FadeOut(pkt_b))

        footer = Text("Same shared secret (2) — never transmitted!", font_size=24, color=GREEN_C, weight="BOLD")
        footer.to_edge(DOWN, buff=0.45)
        self.play(Write(footer))
        self.wait(2.0)


class MerkleProofScene(Scene):
    """Lab 17: O(log n) Merkle inclusion proof & tamper cascade."""

    def construct(self) -> None:
        title = Text("Merkle Tree Inclusion Proof", font_size=38, color=CYAN, weight="BOLD")
        title.to_edge(UP, buff=0.35)
        self.play(Write(title))

        # Positions for 4 levels (8 -> 4 -> 2 -> 1)
        levels_pos = []
        for lvl in range(4):
            count = 8 >> lvl
            y = -2.2 + lvl * 1.45
            width = 11.4
            row = []
            for i in range(count):
                x = -width / 2 + (i + 0.5) * (width / count)
                row.append((x, y))
            levels_pos.append(row)

        edges = {}
        edge_group = VGroup()
        for lvl in range(3):
            for i, (x1, y1) in enumerate(levels_pos[lvl]):
                x2, y2 = levels_pos[lvl + 1][i >> 1]
                line = Line((x1, y1 + 0.28, 0), (x2, y2 - 0.28, 0), color="#28365F", stroke_width=2)
                edges[(lvl, i)] = line
                edge_group.add(line)

        nodes = {}
        labels = {}
        node_group = VGroup()
        for lvl in range(4):
            for i, (x, y) in enumerate(levels_pos[lvl]):
                w = 1.12 if lvl == 0 else (1.5 if lvl < 3 else 2.2)
                rect = RoundedRectangle(
                    width=w, height=0.56, corner_radius=0.1, color="#28365F", fill_color=PANEL_COLOR, fill_opacity=1
                )
                rect.move_to((x, y, 0))
                txt_str = f"tx{i}" if lvl == 0 else ("ROOT" if lvl == 3 else f"H{lvl}.{i}")
                txt = Text(txt_str, font_size=18, color=WHITE).move_to(rect)
                nodes[(lvl, i)] = rect
                labels[(lvl, i)] = txt
                node_group.add(rect, txt)

        self.play(Create(edge_group), FadeIn(node_group), run_time=1.3)
        self.wait(0.4)

        # Highlight proof for tx5
        target = 5
        path_nodes = []
        sib_nodes = []
        idx = target
        for lvl in range(3):
            path_nodes.append((lvl, idx))
            sib_nodes.append((lvl, idx ^ 1))
            idx >>= 1
        path_nodes.append((3, 0))

        note = Text("Prove tx5 is in ROOT using only 3 sibling hashes", font_size=22, color=GOLD_C)
        note.to_edge(DOWN, buff=0.3)
        self.play(Write(note))

        for k in sib_nodes:
            self.play(nodes[k].animate.set_stroke(GOLD_C, width=3).set_fill("#3B3014", opacity=1), run_time=0.45)

        for lvl, i in path_nodes:
            anims = [nodes[(lvl, i)].animate.set_stroke(CYAN, width=3).set_fill("#143347", opacity=1)]
            if lvl < 3:
                anims.append(edges[(lvl, i)].animate.set_stroke(CYAN, width=4))
            self.play(*anims, run_time=0.45)

        self.wait(0.8)

        # Show tamper cascade
        bad_note = Text("Tamper tx5 -> mismatch cascades straight to ROOT!", font_size=22, color=RED_C, weight="BOLD")
        bad_note.move_to(note)
        self.play(FadeOut(note), FadeIn(bad_note), run_time=0.4)

        cascade = []
        for lvl, i in path_nodes:
            cascade.append(nodes[(lvl, i)].animate.set_stroke(RED_C, width=3.5).set_fill("#3E1418", opacity=1))
            if lvl < 3:
                cascade.append(edges[(lvl, i)].animate.set_stroke(RED_C, width=4.5))
        self.play(*cascade, run_time=1.0)
        self.wait(2.0)
