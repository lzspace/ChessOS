"""Executable research draft contract; imported reports never confer trust."""
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Identifier = Annotated[str, Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')]
Uci = Annotated[str, Field(pattern=r'^[a-h][1-8][a-h][1-8][qrbn]?$')]
Text = Annotated[str, Field(max_length=12000)]


class Record(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Module(Record):
    id: str = Field(pattern=r'^[a-z0-9][a-z0-9-]{0,99}$')
    version: str = Field(pattern=r'^\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?$')
    title: str = Field(min_length=1, max_length=200)
    locale: str = 'de-DE'
    perspective: Literal['white', 'black', 'both']
    status: Literal['draft'] = 'draft'
    target_group: Text
    scope: Text
    exclusions: list[Text] = []


class Source(Record):
    id: Identifier
    uri: str = Field(min_length=1, max_length=1000)
    title: Text
    author: Text | None = None
    locator: Text
    accessed_at: str | None = None
    access: Literal['fulltext', 'abstract', 'excerpt', 'unavailable']
    role: Literal['catalog', 'statistics', 'analysis', 'game', 'engine']
    usage: Literal['cleared', 'open']
    usage_note: Text


class Claim(Record):
    id: Identifier
    text: Text
    context: Text
    source_ids: list[Identifier]
    kind: Literal['source_fact', 'engine_supported', 'editorial_judgment']
    status: Literal['pending', 'supported', 'disputed'] = 'pending'


class Objective(Record):
    id: Identifier
    text: Text
    prerequisites: list[Identifier] = []


class Chapter(Record):
    id: Identifier
    title: Text
    objective_ids: list[Identifier]
    path_ids: list[Identifier]
    prerequisite_ids: list[Identifier] = []
    introduction: Text


class Root(Record):
    id: Identifier
    initial_fen: str | None = None
    history: list[Uci] = []


class Position(Record):
    id: Identifier
    fen: str | None = None
    position_key: str | None = None


class Move(Record):
    id: Identifier
    from_node: Identifier
    to_node: Identifier
    uci: Uci
    san: str | None = None
    purpose: Text | None = None
    change: Text | None = None
    attention: Text | None = None
    counterplay: Text | None = None
    alternatives: Text | None = None
    why_now: Text | None = None
    typical_error: Text | None = None
    rule: Text | None = None
    objective_id: Identifier
    claim_ids: list[Identifier]
    role: Literal['repertoire', 'example_error', 'illustration'] = 'repertoire'


class Path(Record):
    id: Identifier
    root_id: Identifier
    start_node: Identifier
    move_ids: list[Identifier] = Field(max_length=100)
    role: Literal['mainline', 'branch', 'exercise']
    selection_reason: Text
    end_condition: Text


class ErrorPattern(Record):
    id: Identifier
    node_id: Identifier
    path_id: Identifier
    ply: int = Field(ge=0, le=100)
    move: Uci
    better_moves: list[Uci]
    refutation: list[Uci]
    objective_id: Identifier
    chapter_id: Identifier
    relationship: Literal['general_skill', 'opening_specific', 'unresolved'] = 'unresolved'
    claim_ids: list[Identifier]
    explanation: Text


class ChoiceOption(Record):
    id: Identifier
    text: str = Field(min_length=1, max_length=4000)


class Exercise(Record):
    id: Identifier
    objective_id: Identifier
    chapter_id: Identifier
    node_id: Identifier
    path_id: Identifier
    ply: int = Field(ge=0, le=100)
    type: Literal['move_choice', 'opponent_response', 'single_choice', 'multiple_choice', 'plan', 'multi_move'] = 'move_choice'
    prompt: Text
    solutions: list[Uci] = []
    options: list[ChoiceOption] = Field(default_factory=list, max_length=12)
    correct_option_ids: list[Identifier] = Field(default_factory=list, max_length=12)
    hints: list[Text] = Field(min_length=3, max_length=3)
    explanation: Text
    claim_ids: list[Identifier]
    transfer: Literal['original', 'near_transfer', 'counterexample'] = 'original'
    family: Identifier

    @model_validator(mode='after')
    def answer_contract(self):
        choice = self.type in ('single_choice', 'multiple_choice')
        if choice:
            ids = [option.id for option in self.options]
            answers = self.correct_option_ids
            if (self.solutions or len(ids) < 2 or len(ids) != len(set(ids)) or not answers
                    or len(answers) != len(set(answers)) or not set(answers) <= set(ids)
                    or self.type == 'single_choice' and len(answers) != 1):
                raise ValueError('Auswahlfrage benötigt eindeutige Optionen und passende Lösungskennungen, keine Zuglösung.')
        elif self.options or self.correct_option_ids:
            raise ValueError('Antwortoptionen sind ausschließlich für Auswahlfragen vorgesehen.')
        return self


class Mapping(Record):
    catalog_version: str
    opening_id: str
    relation: Literal['exact', 'includes', 'subset']
    recognition_nodes: list[Identifier]


class DraftPackage(Record):
    schema_version: Literal['opening-knowledge-draft-v1']
    module: Module
    catalog_mappings: list[Mapping] = []
    sources: list[Source] = Field(max_length=100)
    claims: list[Claim] = Field(max_length=500)
    objectives: list[Objective] = Field(max_length=100)
    chapters: list[Chapter] = Field(max_length=50)
    roots: list[Root] = Field(max_length=50)
    positions: list[Position] = Field(max_length=500)
    moves: list[Move] = Field(max_length=300)
    paths: list[Path] = Field(max_length=100)
    error_patterns: list[ErrorPattern] = Field(default_factory=list, max_length=100)
    exercises: list[Exercise] = Field(default_factory=list, max_length=100)
    structures: list[dict] = []
    statistics: list[dict] = []
    validations: list[dict] = []
    matching_rules: list[dict] = []
    personalization_status: Literal['not_evaluated', 'input_summary_only'] = 'not_evaluated'
    coverage: dict
    open_questions: list[Text] = []
    review_checklist: list[Text] = []
