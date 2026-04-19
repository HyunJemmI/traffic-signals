import math
from typing import Iterable, List, Sequence

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle


Signal = Sequence[int]


COLORS = {
    "G": "#18c43a",
    "Y": "#ffe84a",
    "R": "#ff2b2b",
}

HATCHES = {
    "G": "/",
    "Y": "",
    "R": "\\",
}

LABELS = {
    "G": "Green",
    "Y": "Yellow",
    "R": "Red",
}


def light_state(signal: Signal, second: int) -> str:
    """Return the light color at a 1-based second."""
    green, yellow, red = signal
    period = green + yellow + red
    offset = (second - 1) % period + 1

    if offset <= green:
        return "G"
    if offset <= green + yellow:
        return "Y"
    return "R"


def lcm(values: Iterable[int]) -> int:
    result = 1
    for value in values:
        result = math.lcm(result, value)
    return result


def find_first_all_yellow(signals: Sequence[Signal]) -> int:
    """Return the first second when every light is yellow, or -1."""
    search_limit = lcm(sum(signal) for signal in signals)

    for second in range(1, search_limit + 1):
        if all(light_state(signal, second) == "Y" for signal in signals):
            return second
    return -1


def build_state_rows(signals: Sequence[Signal], end_second: int) -> List[List[str]]:
    return [
        [light_state(signal, second) for second in range(1, end_second + 1)]
        for signal in signals
    ]


def validate_signals(signals: Sequence[Signal]) -> None:
    if not 2 <= len(signals) <= 5:
        raise ValueError("signals length must be between 2 and 5")

    for signal in signals:
        if len(signal) != 3:
            raise ValueError("each signal must contain [G, Y, R]")


def setup_axes(ax: plt.Axes, light_count: int, end_second: int, title: str) -> None:
    ax.set_xlim(0, end_second)
    ax.set_ylim(-0.8, light_count - 0.2)
    ax.set_xticks(range(0, end_second + 1))
    ax.set_xticklabels([str(value) for value in range(0, end_second + 1)], fontsize=10)
    ax.set_yticks(range(light_count))
    ax.set_yticklabels([f"Light {idx}" for idx in range(light_count, 0, -1)], fontsize=11)
    ax.set_xlabel("Seconds", fontsize=12)
    ax.set_title(title, fontsize=14, weight="bold")
    ax.grid(axis="x", color="#d4d4d4", linestyle=":", linewidth=0.8)
    ax.set_axisbelow(True)


def add_legend(ax: plt.Axes) -> None:
    legend_handles = [
        Rectangle((0, 0), 1, 1, facecolor=COLORS[key], edgecolor="black", hatch=HATCHES[key])
        for key in ("G", "Y", "R")
    ]
    legend_labels = [LABELS[key] for key in ("G", "Y", "R")]
    ax.legend(legend_handles, legend_labels, loc="upper right")


def visualize_signals(
    signals: Sequence[Signal],
    end_second: int | None = None,
    pad_seconds: int = 6,
    title: str = "Traffic Light Timeline",
    save_path: str | None = None,
) -> int:
    """
    Draw a per-second timeline for each traffic light.

    Returns the first second when all lights are yellow, or -1.
    """
    validate_signals(signals)

    first_all_yellow = find_first_all_yellow(signals)

    if end_second is None:
        if first_all_yellow != -1:
            end_second = first_all_yellow + pad_seconds
        else:
            end_second = max(sum(signal) for signal in signals) * 4

    rows = build_state_rows(signals, end_second)

    fig_width = max(12, end_second * 0.55)
    fig_height = 1.35 * len(signals) + 2.2
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    bar_height = 0.72
    for row_index, row in enumerate(rows):
        y = len(signals) - 1 - row_index

        for second, state in enumerate(row, start=1):
            rect = Rectangle(
                (second - 1, y - bar_height / 2),
                1,
                bar_height,
                facecolor=COLORS[state],
                edgecolor="black",
                linewidth=1.6,
                hatch=HATCHES[state],
            )
            ax.add_patch(rect)

            ax.text(
                second - 0.5,
                y,
                str(second),
                ha="center",
                va="center",
                fontsize=8,
                color="black",
            )

    if first_all_yellow != -1 and first_all_yellow <= end_second:
        ax.axvline(
            first_all_yellow - 0.5,
            color="#1f3a93",
            linestyle="--",
            linewidth=2.2,
            label=f"All yellow at t={first_all_yellow}",
        )

    setup_axes(ax, len(signals), end_second, title)
    add_legend(ax)

    if first_all_yellow != -1 and first_all_yellow <= end_second:
        ax.text(
            end_second,
            -0.62,
            f"First all-yellow second: {first_all_yellow}",
            ha="right",
            va="center",
            fontsize=11,
            color="#1f3a93",
            weight="bold",
        )
    else:
        ax.text(
            end_second,
            -0.62,
            "No all-yellow second exists in one full combined cycle",
            ha="right",
            va="center",
            fontsize=11,
            color="#8b0000",
            weight="bold",
        )

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=180, bbox_inches="tight")

    plt.show()

    return first_all_yellow


def animate_signals(
    signals: Sequence[Signal],
    end_second: int | None = None,
    pad_seconds: int = 6,
    interval_ms: int = 1000,
    repeat: bool = True,
    title: str = "Traffic Light Timeline (Real-Time)",
) -> int:
    """
    Animate the timeline by filling one second-wide cell at a time.

    The animation keeps looping when repeat=True.
    """
    validate_signals(signals)

    first_all_yellow = find_first_all_yellow(signals)

    if end_second is None:
        if first_all_yellow != -1:
            end_second = first_all_yellow + pad_seconds
        else:
            end_second = max(sum(signal) for signal in signals) * 4

    rows = build_state_rows(signals, end_second)

    fig_width = max(12, end_second * 0.55)
    fig_height = 1.35 * len(signals) + 2.2
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    setup_axes(ax, len(signals), end_second, title)
    add_legend(ax)

    bar_height = 0.72
    time_text = ax.text(
        end_second,
        -0.62,
        "Current second: 0",
        ha="right",
        va="center",
        fontsize=11,
        color="#222222",
        weight="bold",
    )

    status_text = ax.text(
        0,
        len(signals) - 0.05,
        "",
        ha="left",
        va="bottom",
        fontsize=11,
        color="#1f3a93",
        weight="bold",
    )

    if first_all_yellow == -1:
        status_text.set_text("No all-yellow second exists in one full combined cycle")
        status_text.set_color("#8b0000")

    rectangles: List[List[Rectangle]] = []
    labels = []
    for row_index, row in enumerate(rows):
        y = len(signals) - 1 - row_index
        rect_row = []

        for second, state in enumerate(row, start=1):
            rect = Rectangle(
                (second - 1, y - bar_height / 2),
                1,
                bar_height,
                facecolor="white",
                edgecolor="black",
                linewidth=1.2,
            )
            ax.add_patch(rect)
            rect_row.append(rect)

            label = ax.text(
                second - 0.5,
                y,
                str(second),
                ha="center",
                va="center",
                fontsize=8,
                color="#777777",
            )
            labels.append(label)
        rectangles.append(rect_row)

    highlight_line = ax.axvline(
        -0.5,
        color="#1f3a93",
        linestyle="--",
        linewidth=2.2,
        alpha=0.0,
    )

    def update(frame: int):
        current_second = (frame % end_second) + 1 if repeat else min(frame + 1, end_second)

        for row_rectangles, row_states in zip(rectangles, rows):
            for second_index, (rect, state) in enumerate(zip(row_rectangles, row_states), start=1):
                if second_index <= current_second:
                    rect.set_facecolor(COLORS[state])
                    rect.set_hatch(HATCHES[state])
                    rect.set_linewidth(1.6)
                else:
                    rect.set_facecolor("white")
                    rect.set_hatch("")
                    rect.set_linewidth(1.2)

        for second_index, label in enumerate(labels, start=1):
            label.set_color("black" if second_index <= current_second else "#777777")

        time_text.set_text(f"Current second: {current_second}")

        if first_all_yellow != -1 and current_second >= first_all_yellow:
            status_text.set_text(f"All lights yellow together at t={first_all_yellow}")
            status_text.set_color("#1f3a93")
            highlight_line.set_xdata([first_all_yellow - 0.5, first_all_yellow - 0.5])
            highlight_line.set_alpha(1.0)
        else:
            if first_all_yellow != -1:
                status_text.set_text(f"Waiting for all-yellow at t={first_all_yellow}")
                status_text.set_color("#444444")
            highlight_line.set_alpha(0.0)

        artists = [time_text, status_text, highlight_line]
        for row_rectangles in rectangles:
            artists.extend(row_rectangles)
        artists.extend(labels)
        return artists

    animation = FuncAnimation(
        fig,
        update,
        frames=None if repeat else end_second,
        interval=interval_ms,
        blit=False,
        repeat=repeat,
        cache_frame_data=False,
    )

    fig._traffic_animation = animation
    plt.tight_layout()
    plt.show()

    return first_all_yellow


if __name__ == "__main__":
    samples = [
        [[2, 1, 2], [5, 1, 1]],
        [[2, 3, 2], [3, 1, 3], [2, 1, 1]],
        [[3, 3, 3], [5, 4, 2], [2, 1, 2]],
        [[1, 1, 4], [2, 1, 3], [3, 1, 2], [4, 1, 1]],
    ]

    signals = samples[0]
    answer = animate_signals(signals, interval_ms=1000, repeat=True)
    print(f"first all-yellow second = {answer}")
