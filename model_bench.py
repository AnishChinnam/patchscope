"""Fixed binary decision on the first changed hunk. No labels enter the prompt."""

import sys, json, re, time
from pathlib import Path
from review import model
import torch


def classify(text):
    prompt = tok.apply_chat_template(
        [
            dict(
                role="system",
                content="Does this Python excerpt contain a logic error? Respond A for a likely bug or B for correct code.",
            ),
            dict(role="user", content=text[:700]),
        ],
        tokenize=False,
        add_generation_prompt=True,
    )
    x = tok(prompt, return_tensors="pt")
    with torch.inference_mode():
        start = time.perf_counter()
        logits = net(**x).logits[0, -1]
        prob = (
            logits[[tok.encode(k, add_special_tokens=False)[0] for k in "AB"]]
            .softmax(0)[0]
            .item()
        )
    return dict(
        score=round(prob, 5),
        ms=round((time.perf_counter() - start) * 1000, 1),
        tokens=x.input_ids.numel(),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    tok, net = model(sys.argv[2])
    results = []
    for row in json.load(open("paired.json")):
        for p in root.glob("*/bugs/" + row["bug"] + "/bug_patch.txt"):
            if (
                "/" + row["project"] + '"'
                in (p.parents[2] / "project.info").read_text()
            ):
                src = p.read_text(errors="replace")
                marker = "--- a/" + row["path"] + "\n"
                if marker not in src:
                    continue
                pieces = re.split(
                    r"^@@.*?@@.*?$|^diff --git.*?$", src.split(marker, 1)[1], flags=re.M
                )
                if len(pieces) < 2:
                    continue

                def side(mark):
                    return "\n".join(
                        s[1:]
                        for s in pieces[1].splitlines()
                        if s.startswith((" ", mark))
                    )

                if side("-")[:700] == side("+")[:700]:
                    continue
                results.append(
                    dict(
                        project=row["project"],
                        bug=row["bug"],
                        before=classify(side("-")),
                        after=classify(side("+")),
                    )
                )
                Path("scores.json").write_text(json.dumps(results, indent=2))
                break
    print(len(results))
