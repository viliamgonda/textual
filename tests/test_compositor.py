from __future__ import annotations

from textual.app import App, ComposeResult
from textual.containers import Container, VerticalScroll
from textual.widgets import Static


async def test_compositor_scroll_placements():
    """Regression test for https://github.com/Textualize/textual/issues/5249
    The Static should remain visible.
    """

    class ScrollApp(App):
        CSS = """
        Screen {
            overflow: scroll;
        }
        Container {
            width: 200vw;
        }
        #hello {
            width: 20;
            height: 10;
            offset: 50 10;
            background: blue;
            color: white;
        }
        """

        def compose(self) -> ComposeResult:
            with Container():
                yield Static("Hello", id="hello")

        def on_mount(self) -> None:
            self.screen.scroll_to(20, 0, animate=False)

    app = ScrollApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        static = app.query_one("#hello")
        widgets = app.screen._compositor.visible_widgets
        # The static wasn't scrolled out of view, and should be visible
        # This wasn't the case <= v0.86.1
        assert static in widgets


async def test_anchored_container_scrollbar_repaints_on_resize():
    """Regression test for https://github.com/Textualize/textual/issues/6797."""

    class AnchoredApp(App):
        def compose(self) -> ComposeResult:
            with VerticalScroll():
                for n in range(100):
                    yield Static(f"Line {n}")

        def on_mount(self) -> None:
            self.query_one(VerticalScroll).anchor()

    async def render_lines(
        size: tuple[int, int], resize_to: tuple[int, int] | None = None
    ):
        async with AnchoredApp().run_test(size=size) as pilot:
            await pilot.pause()
            if resize_to is not None:
                await pilot.resize_terminal(*resize_to)
                await pilot.pause()
            console = pilot.app.console
            return [
                strip.render(console)
                for strip in pilot.app.screen._compositor.render_strips()
            ]

    assert await render_lines((40, 30), (40, 15)) == await render_lines((40, 15))
    assert await render_lines((40, 15), (40, 30)) == await render_lines((40, 30))
