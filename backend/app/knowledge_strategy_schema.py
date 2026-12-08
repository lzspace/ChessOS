"""Typed editorial strategy attached to an immutable opening-module draft."""
from typing import Annotated, Literal

from pydantic import Field, model_serializer

from .knowledge_types import Identifier, Record, Text, Uci

Square = Annotated[str, Field(pattern=r'^[a-h][1-8]$')]
Sha256 = Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]
Side = Literal['white', 'black']
StatementKind = Literal['source_explicit_paraphrase', 'cross_source_synthesis', 'editorial_interpretation',
                        'unconfirmed_hypothesis']


class SourceWork(Record):
    id: Identifier
    title: Text
    authors: list[Text]
    publication_year: int | None = None
    edition: Text | None = None


class SourceFile(Record):
    id: Identifier
    work_id: Identifier
    locator: Text
    sha256: Sha256 | None = None
    inspection_method: Text | None = None
    access: Text | None = None
    available_content: Text | None = None
    analysis_scope: Text | None = None
    usage: Text | None = None
    pdf_pages: int | None = Field(default=None, ge=1)
    analyzed_pdf_pages: list[int] = []
    limitations: list[Text] = []


class SourcePassage(Record):
    id: Identifier
    file_id: Identifier
    pdf_pages: list[int]
    book_pages: Text | None
    anchor: Text | None
    scope: Text


class CitedRecord(Record):
    id: Identifier
    passage_ids: list[Identifier] = Field(min_length=1)


class VariantContext(Record):
    id: Identifier
    name: Text
    existing_path_ids: list[Identifier]
    scope: Text
    perspective: Literal['white', 'black', 'both']
    exclusions: list[Text] = []


class MechanismDefinition(CitedRecord):
    name: Text
    description: Text
    strategic_goal: Text
    executing_side: Literal['white', 'black', 'both']
    typical_direction: Text
    relevant_pawn_structure: Text
    attack_target: Text
    application_prerequisites: list[Text]
    supporting_pieces: list[Text]
    typical_sequences_and_maneuvers: list[Text]
    opponent_counterplay: list[Text]
    risks: list[Text]
    alternative_plans: list[Text]
    transfer_limits: list[Text]


class KnowledgeClaim(CitedRecord):
    title: Text
    core_idea: Text
    statement_kind: StatementKind
    origin_note: Text
    variant_ids: list[Identifier]
    reference_position_ids: list[Identifier]
    mechanism_ids: list[Identifier]
    external_check_ids: list[Identifier] = []


class ConditionalThreat(Record):
    kind: Text
    description: Text
    conditional_sequence_uci: list[Uci] = Field(min_length=1, max_length=100)


class Threats(Record):
    immediate: list[Text | ConditionalThreat]
    potential: list[Text | ConditionalThreat]
    strategic: list[Text | ConditionalThreat]


class PlanApplication(Record):
    id: Identifier
    claim_id: Identifier
    reference_position_ids: list[Identifier] = Field(min_length=1)
    mechanism_ids: list[Identifier] = Field(min_length=1)
    side: Side
    plan: Text
    counterplay: Text
    preparation: list[Text]
    maneuvers: list[Text]
    threats: Threats
    interrupt_conditions: list[Text]
    alternatives: list[Text]
    transfer_limits: list[Text]


class PieceAt(Record):
    kind: Literal['piece_at']
    square: Square
    piece: Literal['p', 'n', 'b', 'r', 'q', 'k', 'P', 'N', 'B', 'R', 'Q', 'K']
    expected: bool = True


class ClearRay(Record):
    kind: Literal['clear_ray']
    from_square: Square
    to_square: Square
    expected: bool = True


BoardCondition = Annotated[PieceAt | ClearRay, Field(discriminator='kind')]


class BoardAnnotation(Record):
    id: Identifier
    kind: Literal['strategic_direction', 'target', 'key_square', 'weak_pawn', 'pawn_break', 'piece_target',
                  'potential_threat', 'move_candidate', 'numbered_sequence', 'blocker', 'concrete_attack',
                  'passed_pawn']
    from_square: Square | None = None
    to_square: Square | None = None
    mechanism_id: Identifier
    label: Text
    display_stage: Literal['explanation_after_answer']
    promotion: Literal['q', 'r', 'b', 'n'] | None = None
    executable_now: bool = False
    sequence_uci: list[Uci] = Field(default_factory=list, max_length=100)


class ReferencePosition(CitedRecord):
    title: Text
    variant_id: Identifier
    fen: Text
    position_key: Text
    initial_fen: Text
    history_uci: list[Uci] = Field(max_length=600)
    side_to_move: Side
    origin: Literal['existing_course_position', 'source_sequence', 'source_game_mainline',
                    'editorial_reconstruction']
    existing_path_id: Identifier | None
    model_game_id: Identifier | None
    ply: int = Field(ge=0)
    description: Text
    mechanism_ids: list[Identifier]
    annotations: list[BoardAnnotation]
    conditions: list[BoardCondition] = []


class StructureProfile(CitedRecord):
    name: Text
    reference_position_ids: list[Identifier] = Field(min_length=1)
    mechanism_ids: list[Identifier]
    identifying_features: Text
    white_plan: Text
    black_plan: Text
    strategic_risks: Text
    pawn_breaks: list[Text]


class PawnBreak(CitedRecord):
    reference_position_id: Identifier
    executing_side: Side
    pawn_from: Square
    pawn_to: Square
    strategic_goal: Text
    necessary_preparation: Text
    supporting_pieces: list[Text]
    favourable_conditions: list[Text]
    opponent_responses: list[Text]
    premature_push_risks: list[Text]
    possible_structural_consequences: Text
    mechanism_id: Identifier
    execution_semantics: Text
    is_negative_example: bool


class GameSection(Record):
    start_ply: int = Field(ge=0)
    end_ply: int = Field(ge=0)


class GameDecision(Record):
    ply: int = Field(ge=0)
    note: Text


class ModelGame(CitedRecord):
    white: Text
    black: Text
    event: Text
    year: int | None
    result: Literal['1-0', '0-1', '1/2-1/2', '*']
    complete: bool
    variant_id: Identifier
    mechanism_ids: list[Identifier]
    initial_fen: Text
    mainline_uci: list[Uci] = Field(min_length=1, max_length=600)
    reference_position_ids: list[Identifier]
    relevant_sections: list[GameSection]
    critical_decisions: list[GameDecision]
    source_scope: Text
    didactic_use: Text
    opponent_counterplay: Text


GameStudyTopic = Literal['opening', 'structure', 'plan', 'preparation', 'counterplay', 'implementation', 'assessment']


class GameStudyStage(Record):
    topic: GameStudyTopic
    ply: int = Field(ge=0)
    commentary: Text
    mechanism_ids: list[Identifier] = Field(min_length=1)


class ModelGameStudy(Record):
    game_id: Identifier
    stages: list[GameStudyStage]


class CandidateChoiceOption(Record):
    id: Identifier
    text: Text
    feedback: Text


class Arrow(Record):
    from_square: Square
    to_square: Square


class ChoiceAnswer(Record):
    format: Literal['single_choice']
    options: list[CandidateChoiceOption] = Field(min_length=2, max_length=12)
    correct_option_id: Identifier


class SequenceAnswer(Record):
    format: Literal['guided_board_sequence']
    accepted_sequence_uci: list[Uci] = Field(min_length=1, max_length=100)
    learner_move_indices: list[int] = Field(min_length=1)


class SquareAnswer(Record):
    format: Literal['square_select']
    accepted_squares: list[Square] = Field(min_length=1)


class ArrowAnswer(Record):
    format: Literal['arrow_select']
    accepted_arrows: list[Arrow] = Field(min_length=1)


class ExerciseCandidate(CitedRecord):
    existing_chapter_id: Identifier
    existing_objective_id: Identifier
    existing_exercise_id: Identifier | None
    existing_family: Identifier | None
    reference_position_id: Identifier
    comparison_reference_ids: list[Identifier]
    mechanism_ids: list[Identifier]
    learning_objective: Text
    prompt: Text
    answer: Annotated[ChoiceAnswer | SequenceAnswer | SquareAnswer | ArrowAnswer, Field(discriminator='format')]
    rationale: Text
    alternative_solution_scope: Text
    exposure_rule: Text
    transfer_status: Text
    editorial_hold: Text | None = None
    hold_check_ids: list[Identifier] = []


class VariantMechanism(Record):
    variant_id: Identifier
    mechanism_id: Identifier
    relationship: Literal['characteristic', 'regularly_occurring', 'situational',
                          'not_characteristic', 'insufficiently_investigated']
    reference_position_ids: list[Identifier]
    passage_ids: list[Identifier]
    limitation: Text


class VariantComparison(Record):
    id: Identifier
    kind: Text
    references: list[Identifier] = Field(min_length=2)
    mechanisms: list[Identifier]
    same_position: bool
    conclusion: Text


class SourceDisagreement(CitedRecord):
    kind: Text
    reference_ids: list[Identifier]
    issue: Text
    resolution: Text
    status: Text


class OpenQuestion(Record):
    id: Identifier
    priority: Text
    chapters: list[Identifier]
    question: Text
    reason: Text
    blocks: list[Text]


class ExternalCheck(Record):
    id: Identifier
    reference_position_id: Identifier


class LessonApplication(Record):
    chapter_id: Identifier
    reference_position_id: Identifier
    plan_ids: list[Identifier] = Field(min_length=1)
    structure_ids: list[Identifier] = Field(min_length=1)
    model_game_id: Identifier
    candidate_id: Identifier


GuideTopic = Literal['idea', 'structure', 'plan', 'counterplay', 'development', 'pawn_breaks',
                     'theory', 'mistakes', 'model_games', 'mechanisms', 'practice']


class GuideSection(Record):
    topic: GuideTopic
    text: Annotated[str, Field(min_length=1, max_length=4000)]
    reference_ids: list[Identifier] = Field(min_length=1)
    passage_ids: list[Identifier] | None = Field(default=None, min_length=1, max_length=20)

    @model_serializer(mode='wrap')
    def preserve_previous_drafts(self, handler):
        data = handler(self)
        if self.passage_ids is None:
            data.pop('passage_ids', None)
        return data


class ChapterGuide(Record):
    chapter_id: Identifier
    sections: list[GuideSection]
    mechanism_ids: list[Identifier] = Field(min_length=1)
    model_game_ids: list[Identifier] = []
    practice_candidate_id: Identifier
    practice_exercise_id: Identifier


class TransferCheck(Record):
    prompt: Text
    options: list[CandidateChoiceOption] = Field(min_length=2, max_length=6)
    correct_option_id: Identifier


class TransferCase(Record):
    comparison_id: Identifier
    chapter_id: Identifier
    reference_ids: tuple[Identifier, Identifier]
    title: Text
    common: Text
    difference: Text
    boundary: Text
    check: TransferCheck | None = None


PracticeKind = Literal['threat', 'direction', 'key_square', 'development', 'maneuver', 'pawn_break',
                       'prophylaxis', 'plan', 'comparison', 'mistake', 'transfer', 'sparring']
BoardRegion = Literal['queenside', 'center', 'kingside']


class RegionAnswer(Record):
    format: Literal['region']
    regions: list[BoardRegion] = Field(min_length=1, max_length=3)


class ExplainedMove(Record):
    uci: Uci
    feedback: Text


class MoveAnswer(Record):
    format: Literal['move']
    moves: list[ExplainedMove] = Field(min_length=1, max_length=8)


class PracticeChoice(Record):
    format: Literal['choice']
    options: list[CandidateChoiceOption] = Field(min_length=2, max_length=6)
    correct_option_ids: list[Identifier] = Field(min_length=1, max_length=5)


class ComparisonAnswer(Record):
    format: Literal['comparison']
    reference_ids: list[Identifier] = Field(min_length=2, max_length=4)
    correct_reference_ids: list[Identifier] = Field(min_length=1, max_length=3)


class SparringAnswer(Record):
    format: Literal['sparring']
    turns: int = Field(ge=2, le=5)
    goal_moves: list[Uci] = Field(min_length=1, max_length=8)


PracticeAnswer = Annotated[
    RegionAnswer | MoveAnswer | PracticeChoice | ComparisonAnswer | SparringAnswer |
    ArrowAnswer | SquareAnswer | SequenceAnswer, Field(discriminator='format')]


class StrategyExercise(CitedRecord):
    kind: PracticeKind
    chapter_id: Identifier
    objective_id: Identifier
    mechanism_ids: list[Identifier] = Field(min_length=1)
    reference_id: Identifier
    continuation_uci: list[Uci] = Field(default_factory=list, max_length=10)
    candidate_id: Identifier | None = None
    prompt: Text
    hint: Text
    explanation: Text
    answer: PracticeAnswer


class StrategyDraft(Record):
    schema_version: Literal['opening-strategy-draft-v1']
    base_version: str
    baseline_sha256: Sha256
    artifacts: dict[str, Sha256]
    external_checks: list[ExternalCheck]
    works: list[SourceWork]
    files: list[SourceFile]
    passages: list[SourcePassage]
    variants: list[VariantContext]
    mechanisms: list[MechanismDefinition]
    claims: list[KnowledgeClaim]
    plan_applications: list[PlanApplication]
    references: list[ReferencePosition]
    structures: list[StructureProfile]
    pawn_breaks: list[PawnBreak]
    model_games: list[ModelGame]
    candidates: list[ExerciseCandidate]
    coverage: list[VariantMechanism]
    comparisons: list[VariantComparison]
    disagreements: list[SourceDisagreement]
    open_questions: list[OpenQuestion]
    lessons: list[LessonApplication] = []
    chapter_guides: list[ChapterGuide] | None = None
    transfer_cases: list[TransferCase] | None = None
    model_game_studies: list[ModelGameStudy] | None = None
    practice_exercises: list[StrategyExercise] | None = Field(default=None, min_length=1, max_length=100)

    @model_serializer(mode='wrap')
    def preserve_previous_drafts(self, handler):
        data = handler(self)
        if self.chapter_guides is None:
            data.pop('chapter_guides', None)
        if self.transfer_cases is None:
            data.pop('transfer_cases', None)
        if self.model_game_studies is None:
            data.pop('model_game_studies', None)
        if self.practice_exercises is None:
            data.pop('practice_exercises', None)
        return data
