from typing import Literal
from pydantic import BaseModel, Field

Visibility = Literal["public", "private", "protected", "package", "unspecified"]
EntityKind = Literal["class", "interface", "enum", "abstract class"]
RelationType = Literal[
    "inheritance",
    "realization",
    "composition",
    "aggregation",
    "association",
    "dependency",
]


class ParamIR(BaseModel):
    name: str
    type: str = "Any"


class AttributeIR(BaseModel):
    name: str
    type: str = "Any"
    visibility: Visibility = "public"


class MethodIR(BaseModel):
    name: str
    params: list[ParamIR] = Field(default_factory=list)
    returns: str = "void"
    visibility: Visibility = "public"


class EntityIR(BaseModel):
    id: str
    name: str
    kind: EntityKind
    attributes: list[AttributeIR] = Field(default_factory=list)
    methods: list[MethodIR] = Field(default_factory=list)


class RelationshipIR(BaseModel):
    source: str  # Entity ID (e.g., "ent_Customer")
    target: str  # Entity ID (e.g., "ent_Order")
    type: RelationType
    source_multiplicity: str | None

class DataModelIR(BaseModel):
    entities: list[EntityIR] = Field(default_factory=list)
    relationships: list[RelationshipIR] = Field(default_factory=list)