"""Exact, exhaustive validation of a Clear Mastermind strategy certificate."""
import argparse
import itertools
import json
import sys
from pathlib import Path


class Rejected(Exception):
    def __init__(self, reason, witness=None):
        super().__init__(reason)
        self.witness = witness


def reject_number(text):
    raise Rejected("non-integer JSON number: " + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Rejected("duplicate JSON field: " + key)
        result[key] = value
    return result


def load_json(path):
    if path.is_symlink():
        raise Rejected("symbolic link is not an artifact file: " + path.name)
    if not path.is_file():
        raise Rejected("missing regular file: " + path.name)
    try:
        return json.loads(path.read_text(encoding="utf-8"),
                          parse_float=reject_number, parse_constant=reject_number,
                          object_pairs_hook=unique_object)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Rejected("invalid JSON in " + path.name + ": " + str(exc)) from exc


def fields(value, required, optional, where):
    if type(value) is not dict:
        raise Rejected(where + " must be an object")
    missing = set(required) - value.keys()
    if missing:
        raise Rejected(where + " missing fields: " + ", ".join(sorted(missing)))
    extra = value.keys() - set(required) - set(optional)
    if extra:
        raise Rejected(where + " unknown fields: " + ", ".join(sorted(extra)))


def feedback(guess, secret):
    # Greens are removed before counting available secret letters. Consume the
    # remaining letters in increasing guess-position order, not reverse order.
    colours = ["B"] * len(guess)
    remaining = {}
    for i, (x, y) in enumerate(zip(guess, secret)):
        if x == y:
            colours[i] = "G"
        else:
            remaining[y] = remaining.get(y, 0) + 1
    for i, x in enumerate(guess):
        if colours[i] != "G" and remaining.get(x, 0):
            colours[i] = "Y"
            remaining[x] -= 1
    return "".join(colours)


def validate_tree(root, k, n):
    # Inspect even unreachable children: they may not contain invalid schemas,
    # but their depth is deliberately not restricted by the play deadline.
    pending = [root]
    while pending:
        node = pending.pop()
        fields(node, {"guess"}, {"next"}, "tree node")
        guess = node["guess"]
        if type(guess) is not list:
            raise Rejected("guess must be an array")
        if len(guess) != n:
            raise Rejected("guess dimension does not equal params.n")
        for letter in guess:
            if type(letter) is not int:
                raise Rejected("guess letter must be an integer (not a boolean)")
            if not 1 <= letter <= k:
                raise Rejected("guess letter outside 1..params.k")
        children = node.get("next", {})
        if type(children) is not dict:
            raise Rejected("node.next must be an object")
        for response, child in children.items():
            if len(response) != n:
                raise Rejected("feedback key dimension does not equal params.n")
            if any(c not in "GYB" for c in response):
                raise Rejected("feedback key has a colour outside G,Y,B")
            if response == "G" * n:
                raise Rejected("all-Green feedback must not have a child")
            pending.append(child)


def check_all_secrets(root, k, n, d):
    for secret in itertools.product(range(1, k + 1), repeat=n):
        node = root
        history = []
        for round_number in range(1, d + 1):
            guess = node["guess"]
            response = feedback(guess, secret)
            history.append({"guess": guess, "feedback": response})
            if response == "G" * n:
                break
            counterexample = {"secret": secret, "round": round_number,
                              "history": history}
            if round_number == d:
                raise Rejected("secret not guessed within params.d rounds", counterexample)
            children = node.get("next", {})
            if response not in children:
                raise Rejected("missing child for reachable feedback " + response,
                               counterexample)
            node = children[response]


def verify(params_path, artifacts):
    params = load_json(params_path)
    fields(params, {"k", "n", "d"}, set(), "params")
    for name in ("k", "n", "d"):
        if type(params[name]) is not int or params[name] <= 0:
            raise Rejected("params." + name + " must be a positive integer")
    if artifacts.is_symlink() or not artifacts.is_dir():
        raise Rejected("artifacts must be a directory, not a symbolic link")
    result = load_json(artifacts / "result.json")
    fields(result, {"exists"}, set(), "result.json")
    if type(result["exists"]) is not bool:
        raise Rejected("result.exists must be a boolean")
    expected = {"result.json", "witness.json"} if result["exists"] else {"result.json"}
    actual = {p.name for p in artifacts.iterdir()}
    missing = expected - actual
    if missing:
        raise Rejected("missing artifact files: " + ", ".join(sorted(missing)))
    extra = actual - expected
    if extra:
        raise Rejected("unknown artifact files: " + ", ".join(sorted(extra)))
    if not result["exists"]:
        raise Rejected("exists false is not accepted for this witness problem")
    witness = load_json(artifacts / "witness.json")
    fields(witness, {"k", "n", "d", "tree"}, set(), "witness.json")
    for name in ("k", "n", "d"):
        if type(witness[name]) is not int or witness[name] != params[name]:
            raise Rejected("witness." + name + " does not equal params." + name)
    k, n, d = (params[name] for name in ("k", "n", "d"))
    validate_tree(witness["tree"], k, n)
    check_all_secrets(witness["tree"], k, n, d)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", required=True, type=Path)
    parser.add_argument("--artifacts", required=True, type=Path)
    try:
        args = parser.parse_args()
        verify(args.params, args.artifacts)
    except Rejected as exc:
        print("REJECT: " + str(exc))
        if exc.witness is not None:
            print("WITNESS: " + json.dumps(exc.witness, separators=(",", ":")))
        return 1
    except (OSError, RecursionError) as exc:
        print("REJECT: unable to read or process artifact: " + str(exc))
        return 1
    print("VERIFIED: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
