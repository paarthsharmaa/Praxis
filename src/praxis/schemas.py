"""Typed dashboard output and prediction inputs."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ProjectId = Literal["titanic", "iris", "movies"]
Task = Literal["Classification", "Regression"]


class ValueModel(BaseModel):
    """Immutable values shared between training and presentation."""

    model_config = ConfigDict(frozen=True)


class ProjectSummary(ValueModel):
    id: ProjectId
    title: str
    task: Task


class FieldError(ValueModel):
    field: str
    message: str


class Metric(ValueModel):
    label: str
    value: str
    detail: str


class Score(ValueModel):
    label: str
    value: float


class Point(ValueModel):
    x: float
    y: float


class ReportRow(ValueModel):
    label: str
    precision: str
    recall: str
    f1: str
    support: int


class InputField(ValueModel):
    name: str
    label: str
    kind: Literal["number", "select", "text"] = "number"
    value: str
    min: float | None = None
    max: float | None = None
    step: str = "any"
    options: list[str] = Field(default_factory=list)


class Project(ValueModel):
    id: ProjectId
    title: str
    subtitle: str
    description: str
    task: Task
    algorithm: str
    rows: int
    raw_rows: int
    train_rows: int
    test_rows: int
    feature_count: int
    duration: str
    metrics: list[Metric]
    comparisons: list[Score]
    labels: list[str]
    confusion: list[list[int]]
    points: list[Point]
    importances: list[Score]
    sample_columns: list[str]
    sample_rows: list[list[str]]
    fields: list[InputField]
    notes: list[str]
    report: list[ReportRow]


class Prediction(ValueModel):
    value: str
    detail: str
    probabilities: list[Score] = Field(default_factory=list)


class TitanicInput(ValueModel):
    pclass: int = Field(default=3, ge=1, le=3)
    age: float = Field(default=28, ge=0, le=100, allow_inf_nan=False)
    sibsp: int = Field(default=0, ge=0, le=10)
    parch: int = Field(default=0, ge=0, le=10)
    fare: float = Field(default=15, ge=0, le=1000, allow_inf_nan=False)
    sex: Literal["female", "male"] = "female"
    embarked: Literal["C", "Q", "S"] = "S"


class IrisInput(ValueModel):
    sepal_length: float = Field(default=5.1, ge=1, le=12, allow_inf_nan=False)
    sepal_width: float = Field(default=3.5, ge=0.1, le=8, allow_inf_nan=False)
    petal_length: float = Field(default=1.4, ge=0.1, le=10, allow_inf_nan=False)
    petal_width: float = Field(default=0.2, ge=0.1, le=5, allow_inf_nan=False)


class MovieInput(ValueModel):
    year: int = Field(default=2015, ge=1900, le=2030)
    duration: float = Field(default=120, ge=1, le=500, allow_inf_nan=False)
    votes: int = Field(default=1000, ge=0, le=100_000_000)
    genre: str = Field(default="Drama", min_length=1, max_length=100)
    director: str = Field(default="Unknown", min_length=1, max_length=200)
    actor_1: str = Field(default="Unknown", min_length=1, max_length=200)
    actor_2: str = Field(default="Unknown", min_length=1, max_length=200)
    actor_3: str = Field(default="Unknown", min_length=1, max_length=200)
