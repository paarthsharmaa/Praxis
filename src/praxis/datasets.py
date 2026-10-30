"""Load bundled CSV datasets without requiring a network connection."""

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final, assert_never

import numpy as np
from numpy.typing import NDArray

from praxis.schemas import InputField, IrisInput, MovieInput, ProjectId, TitanicInput

DATA: Final = Path(__file__).parent / "data"


@dataclass(frozen=True, slots=True)
class Dataset:
    """Raw feature strings remain unencoded until after the train/test split."""

    id: ProjectId
    title: str
    subtitle: str
    description: str
    columns: tuple[str, ...]
    names: tuple[str, ...]
    numeric_count: int
    records: list[list[str]]
    target: NDArray[np.float64]
    labels: list[str]
    raw_rows: int
    fields: list[InputField]


def load_dataset(project_id: ProjectId) -> Dataset:
    """Load feature columns and target labels for each experiment."""
    with (DATA / f"{project_id}.csv").open(encoding="utf-8", newline="") as stream:
        raw = list(csv.DictReader(stream))
    match project_id:
        case "titanic":
            columns = ("Pclass", "Age", "SibSp", "Parch", "Fare", "Sex", "Embarked")
            names = ("pclass", "age", "sibsp", "parch", "fare", "sex", "embarked")
            return Dataset(
                project_id,
                "Titanic survival",
                "A passenger's chance of survival",
                "Explore how passenger characteristics relate to survival aboard the Titanic.",
                columns,
                names,
                5,
                [[r[c] for c in columns] for r in raw],
                np.array([float(r["Survived"]) for r in raw]),
                ["Did not survive", "Survived"],
                len(raw),
                make_fields(TitanicInput().model_dump(), columns, names),
            )
        case "iris":
            columns = ("sepal_length", "sepal_width", "petal_length", "petal_width")
            labels = sorted({r["species"] for r in raw})
            return Dataset(
                project_id,
                "Iris classification",
                "Four measurements. Three species.",
                "Compare four classic classifiers on the measurements of iris flowers.",
                columns,
                columns,
                4,
                [[r[c] for c in columns] for r in raw],
                np.array([float(labels.index(r["species"])) for r in raw]),
                [s.replace("Iris-", "").capitalize() for s in labels],
                len(raw),
                make_fields(IrisInput().model_dump(), columns, columns),
            )
        case "movies":
            rows = [r for r in raw if r["Rating"]]
            for r in rows:
                r["Year"] = "".join(re.findall(r"\d{4}", r["Year"]))
                r["Duration"] = r["Duration"].replace(" min", "")
                r["Votes"] = r["Votes"].replace(",", "")
                r["Genre"] = r["Genre"].split(",")[0]
            columns = (
                "Year",
                "Duration",
                "Votes",
                "Genre",
                "Director",
                "Actor 1",
                "Actor 2",
                "Actor 3",
            )
            names = (
                "year",
                "duration",
                "votes",
                "genre",
                "director",
                "actor_1",
                "actor_2",
                "actor_3",
            )
            return Dataset(
                project_id,
                "Movie rating prediction",
                "Behind the audience rating",
                "Estimate IMDb ratings from Indian movie metadata, cast, and audience votes.",
                columns,
                names,
                3,
                [[r[c] for c in columns] for r in rows],
                np.array([float(r["Rating"]) for r in rows]),
                [],
                len(raw),
                make_fields(MovieInput().model_dump(), columns, names),
            )
        case unreachable:
            assert_never(unreachable)


def make_fields(
    defaults: dict[str, str | int | float],
    columns: tuple[str, ...],
    names: tuple[str, ...],
) -> list[InputField]:
    """Expose human labels and bounds consistent with the request models."""
    bounds: Final = {
        "age": (0, 100),
        "sibsp": (0, 10),
        "parch": (0, 10),
        "fare": (0, 1000),
        "sepal_length": (1, 12),
        "sepal_width": (0.1, 8),
        "petal_length": (0.1, 10),
        "petal_width": (0.1, 5),
        "year": (1900, 2030),
        "duration": (1, 500),
        "votes": (0, 100_000_000),
    }
    selects: Final = {
        "pclass": ["1", "2", "3"],
        "sex": ["female", "male"],
        "embarked": ["C", "Q", "S"],
    }
    integer_names: Final = {"year", "votes", "sibsp", "parch"}
    fields: list[InputField] = []
    for col, name in zip(columns, names, strict=True):
        label = {
            "pclass": "Passenger class",
            "sibsp": "Siblings / spouses aboard",
            "parch": "Parents / children aboard",
            "fare": "Fare (pounds)",
            "embarked": "Embarked (C / Q / S)",
            "duration": "Duration (minutes)",
        }.get(name, col.replace("_", " ").capitalize())
        if name.endswith(("length", "width")):
            label += " (cm)"
        if name in selects:
            fields.append(
                InputField(
                    name=name,
                    label=label,
                    kind="select",
                    value=str(defaults[name]),
                    options=selects[name],
                )
            )
        elif name in bounds:
            lo, hi = bounds[name]
            fields.append(
                InputField(
                    name=name,
                    label=label,
                    value=str(defaults[name]),
                    min=lo,
                    max=hi,
                    step="1" if name in integer_names else "any",
                )
            )
        else:
            fields.append(
                InputField(name=name, label=label, kind="text", value=str(defaults[name]))
            )
    return fields
