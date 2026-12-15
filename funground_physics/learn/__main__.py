"""python -m funground_physics.learn NAME [keys|random|train]

    keys    play it yourself with the arrow keys (the default)
    random  watch random actions
    train   train a small agent with the cross-entropy method, then watch it
"""
import sys

from . import cross_entropy, evaluate, make, play


def main(argv: list[str]) -> None:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    env = make(argv[0])
    mode = argv[1] if len(argv) > 1 else "keys"
    if mode == "train":
        def progress(generation, score, _policy):
            print(f"generation {generation + 1}: best score {score:.1f}")
        agent = cross_entropy(env, generations=15, progress=progress)
        print(f"test score: {evaluate(env, agent):.1f}")
        play(env, agent)
    else:
        play(env, "random" if mode == "random" else None)


main(sys.argv[1:])
