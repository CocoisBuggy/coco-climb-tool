import strawberry
from datetime import date
from enum import Enum
from typing import Annotated
from typing import NewType

MUUID = strawberry.scalar(
    NewType("MUUID", object),
    description="Mongo uuid custom scalar type",
    serialize=lambda v: v,
    parse_value=lambda v: v,
)


@strawberry.type
class Query:
    climb: Climb | None
    area: Area | None
    areas: list[Area | None] | None
    bulk_areas: list[Area | None] | None = strawberry.field(
        description="""
Bulk download an area and its children starting from ancestors paths (inclusive).
To keep payload at a reasonable size ancestors must have at least 2 elements.
"""
    )
    stats: Stats | None
    crags_near: list[CragsNear | None] | None
    crags_within: list[Area | None] | None
    countries: list[Area | None] | None
    organization: Organization | None
    organizations: list[Organization | None] | None
    media: MediaWithTags | None = strawberry.field(
        description="Get single media object."
    )
    get_media_for_feed: list[MediaByUsers | None] | None = strawberry.field(
        description="Get recent media with tags group by users."
    )
    get_user_media: list[MediaWithTags | None] | None = strawberry.field(
        description="Get all media belonging to a user (media with or without tags)."
    )
    get_user_media_pagination: UserMedia | None = strawberry.field(
        description="""
Get media cursor with pagination support.  We only support forward cursor.
See 
- https://graphql.org/learn/pagination/
- https://relay.dev/graphql/connections.htm
"""
    )
    area_media_pagination: AreaMedia | None = strawberry.field(
        description="Get media cursor with paginationg for an area"
    )
    climb_media_pagination: ClimbMedia | None = strawberry.field(
        description="Get media cursor with paginationg for a climb"
    )
    get_tags_leaderboard: TagsLeaderboard | None = strawberry.field(
        description="Get a list of users and their tagged photo count."
    )
    user_ticks: list[TickType | None] | None = strawberry.field(
        description="Gets all of the users current ticks by their Auth-0 userId or username"
    )
    user_ticks_by_climb_id: list[TickType | None] | None = strawberry.field(
        description="""
Gets all of the users current ticks for a specific climb by their
Auth-0 userId and Open-Beta ClimbId
"""
    )
    get_change_history: list[History | None] | None
    get_area_history: list[History | None] | None
    get_organization_history: list[History | None] | None
    get_tags: GetTagResponse | None
    user: UserPublicProfile
    user_page: UserPublicPage
    username_exists: bool | None = strawberry.field(
        description="Check to see if a username already exists in the database."
    )
    get_username: UsernameDetail | None = strawberry.field(
        description="Get username object by user uuid"
    )
    get_user_public_profile_by_uuid: UserPublicProfile | None = strawberry.field(
        description="Get user public profile"
    )
    get_user_public_page: UserPublicPage | None = strawberry.field(
        description="A users page is their profile + their media (paginated)"
    )


@strawberry.type(description="A climbing route or a boulder problem")
class Climb:
    id: strawberry.ID
    uuid: strawberry.ID = strawberry.field(
        description="""
The UUID of the climb is the field used for identification.
The id field is used in internal database relations, most GQL
queries will use the uuid field.
"""
    )
    name: str = strawberry.field(
        description="The name that this climb is commonly identified by"
    )
    fa: str | None = strawberry.field(
        description="First ascent, if known. Who was the first person to climb this route?"
    )
    length: int = strawberry.field(
        description="Total length in meters if known (-1 otherwise)"
    )
    bolts_count: int | None = strawberry.field(
        description="Number of bolts/permanent anchors, if known (-1 otherwise)"
    )
    pitches: list[Pitch | None] | None = strawberry.field(
        description="List of Pitch objects representing individual pitches of a multi-pitch climb"
    )
    grades: GradeType | None = strawberry.field(
        description="The grade(s) assigned to this climb. See GradeType documentation"
    )
    grade_context: str | None = strawberry.field(
        description="""
Grade systems have minor variations between countries.
gradeContext is a short abbreviated string that identifies the
context in which the grade was assigned.
"""
    )
    type: ClimbType
    safety: SafetyEnum | None
    metadata: ClimbMetadata
    content: Content = strawberry.field(
        description="""
Composable attributes for this climb, these are the bread and butter
guidebook-like data that make up the bulk of the text beta for this climb
"""
    )
    path_tokens: list[str] | None = strawberry.field(
        description="""
Area names traversing up the hierarchy from this climbs immediate
parent to the root area.
"""
    )
    ancestors: list[str] | None = strawberry.field(
        description="""
Area UUIDs traversing up the heirarchy from this climbs immediate
parent to the root area.
"""
    )
    media: list[MediaWithTags | None] | None = strawberry.field(
        description="Media associated with this climb"
    )
    media_pagination: ClimbMedia | None = strawberry.field(
        description="Paginated media for this climb"
    )
    yds: str | None
    parent: Area = strawberry.field(description="The parent area object")
    author_metadata: AuthorMetadata = strawberry.field(
        description="Metadata about creation & update of this climb"
    )
    ticks: list[TickType | None] | None = strawberry.field(
        description="User ticks of this climb"
    )


@strawberry.input(
    description="""
This EmbeddedClimbMediaInput is different from the ClimbMediaInput in Media.gql because we don't need to
include the climbUuid (which is required over in the paginated Media query). Here in the climb query,
the climbUuid is already included in top level of the query.
"""
)
class EmbeddedClimbMediaInput:
    max_files: int | None = strawberry.field(
        description="Max number of objects return.  Ignore when using with pagination query."
    )
    first: int | None = strawberry.field(
        description="Number of objects per page (Default = 6)."
    )
    after: strawberry.ID | None = strawberry.field(
        description="Returning page data after this cursor (exclusive).  Return the first page if omitted."
    )


@strawberry.type
class ClimbMetadata:
    lat: float | None
    lng: float | None
    left_right_index: int | None
    left_right_index: int | None
    mp_id: str | None = strawberry.field(
        description="If this climb originated from Mountain Project, this is the ID"
    )
    climb_id: strawberry.ID
    climb_id: strawberry.ID


@strawberry.type(
    description="""
Composable attributes for this climb, these are the bread and butter
guidebook-like data that make up the bulk of the text beta for this climb
"""
)
class Content:
    description: str | None = strawberry.field(
        description="""
The description of this climb, this is the main text field for this climb.
This contains beta, visual descriptors, and any other information useful
to identifying and attempting the climb
"""
    )
    location: str | None = strawberry.field(
        description="""
Information regarding Approach and other location context for this climb.
Could also include information about the situation of this specific climb.
"""
    )
    protection: str | None = strawberry.field(
        description="""
What do climbers need to know about making a safe attempt of this climb?
What gear do they need, what are the hazards, etc.
"""
    )


@strawberry.type(
    description="""
What sort of climb is this? Routes can combine these fields, which is why
this is not an enumeration.

For example, a route may be a sport route, but also a top rope route.
"""
)
class ClimbType:
    trad: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Traditional_climbing"
    )
    sport: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Sport_climbing"
    )
    bouldering: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Bouldering"
    )
    deepwatersolo: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Deep-water_soloing"
    )
    alpine: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Alpine_climbing"
    )
    snow: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Ice_climbing"
    )
    ice: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Ice_climbing"
    )
    mixed: bool | None
    aid: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Aid_climbing"
    )
    tr: bool | None = strawberry.field(
        description="https://en.wikipedia.org/wiki/Top_rope_climbing"
    )


@strawberry.type(
    description="""
There are a number of grading systems around the world, this enum
specifies the system. Developers will then use the key to best understand
its value.

https://en.wikipedia.org/wiki/Grade_(climbing)
"""
)
class GradeType:
    vscale: str | None = strawberry.field(
        description="[read more about vscale](https://www.99boulders.com/bouldering-grades#v-scale)"
    )
    yds: str | None = strawberry.field(
        description="""
Yosemite Decimal System
https://en.wikipedia.org/wiki/Grade_(climbing)#Yosemite_Decimal_System
"""
    )
    ewbank: str | None = strawberry.field(
        description="""
Ewbank grade
https://en.wikipedia.org/wiki/Grade_(climbing)#Ewbank
"""
    )
    french: str | None
    brazilian_crux: str | None
    font: str | None = strawberry.field(
        description="""
Fontainebleau grading system, the most widely used grading system in Europe.
Mostly used for bouldering.
https://www.99boulders.com/bouldering-grades#font-scale-aka-fontainebleau-scale
"""
    )
    uiaa: str | None = strawberry.field(
        description="""
UIAA grading system, typically used in Central Europe (e.g. Germany, Austria, Switzerland).
Uses Arabic numerals, e.g. "7-", "7", "7+". (Roman numerals, like "VII-", are not supported).
https://en.wikipedia.org/wiki/Grade_(climbing)#UIAA
"""
    )
    wi: str | None = strawberry.field(
        description="""
Water Ice Grading System
https://en.wikipedia.org/wiki/Ice_climbing#WI-grades
"""
    )


@strawberry.enum
class SafetyEnum(Enum):
    UNSPECIFIED = "UNSPECIFIED"
    PG = "PG"
    PG13 = "PG13"
    runout = "runout"
    terrain = "terrain"
    R = "R"
    X = "X"


@strawberry.type
class Pitch:
    id: strawberry.ID
    parent_id: strawberry.ID
    pitch_number: int
    grades: GradeType | None
    type: ClimbType | None
    length: int | None
    bolts_count: int | None
    description: str | None


@strawberry.type(description="A climbing area, wall or crag")
class Area:
    id: strawberry.ID
    uuid: strawberry.ID = strawberry.field(
        description="We use UUID for identification of areas. The id field is used in internal database relations."
    )
    area_name: str = strawberry.field(
        description="The name that this area is commonly identified by"
    )
    area_name: str
    short_code: str | None = strawberry.field(
        description="ShortCodes are short, globally uniqe codes that identify significant climbing areas"
    )
    metadata: AreaMetadata
    climbs: list[Climb | None] | None = strawberry.field(
        description="""
The climbs that appear within this area. If this area is a leaf node, then these climbs can be understood
as appearing physically on - rather than within - this area.
"""
    )
    children: list[Area | None] | None = strawberry.field(
        description="""
The areas that appear within this area. If this area is a leaf node,
you will not expect to see any child areas.
"""
    )
    ancestors: list[str | None] = strawberry.field(
        description="UUIDs of this areas parents, traversing up the heirarchy to the root area."
    )
    path_tokens: list[str | None] = strawberry.field(
        description="areaNames of this areas parents, traversing up the heirarchy to the root area."
    )
    aggregate: AggregateType | None = strawberry.field(
        description="statistics about this area"
    )
    content: AreaContent | None
    path_hash: str | None = strawberry.field(
        description="pathTokens hashed into a single string"
    )
    grade_context: str = strawberry.field(
        description="""
Grade systems have minor variations between countries.
gradeContext is a short abbreviated string that identifies the
context in which the grade was assigned.

Area grade contexts will be inherited by its nearest child climbs.
"""
    )
    density: float = strawberry.field(description="total climbs per km sq")
    total_climbs: int = strawberry.field(
        description="The total number of climbs in this area"
    )
    media: list[MediaWithTags | None] | None = strawberry.field(
        description="Media associated with this area, or its child climbs"
    )
    media_pagination: AreaMedia | None = strawberry.field(
        description="Paginated media for this area"
    )
    author_metadata: AuthorMetadata = strawberry.field(
        description="Metadata about creation & update of this area"
    )
    organizations: list[Organization | None] | None = strawberry.field(
        description="Organizations associated with this area or its parent areas"
    )
    image_byte_sum: int = strawberry.field(
        description="""
If you were to sum all approximate image sizes for this area, you get
a kind of picture of what the cost to cache all of the media in a given
area might be. You could use this to indicate a recommended compression
ratio or maybe know ahead of time if a given cache exercise would exceed
current storage capacity.
"""
    )


@strawberry.input(
    description="""
This EmbeddedAreaMediaInput is different from the AreaMediaInput in Media.gql because we don't need to
include the areaUuid (which is required over in the paginated Media query). Here in the area query,
the areaUuid is already included in top level of the query
"""
)
class EmbeddedAreaMediaInput:
    max_files: int | None = strawberry.field(
        description="Max number of objects return.  Ignore when using with pagination query."
    )
    first: int | None = strawberry.field(
        description="Number of objects per page (Default = 6)."
    )
    after: strawberry.ID | None = strawberry.field(
        description="Returning page data after this cursor (exclusive).  Return the first page if omitted."
    )


@strawberry.type
class AreaMetadata:
    is_destination: bool
    leaf: bool = strawberry.field(
        description="""
If this is true, this area has no children and is a leaf node.
This means that the area is a crag, boulder or wall that has
climbs as its direct decendents.
If both leaf and isBoulder are true:
  - This area is a boulder.
  - climbs[] may only contain boulder problems.
"""
    )
    is_boulder: bool | None = strawberry.field(
        description="If this is true, this area is a bouldering area or an individual boulder."
    )
    lat: float | None = strawberry.field(
        description="centroid latitude of this areas bounding box"
    )
    lng: float | None = strawberry.field(
        description="centroid longitude of this areas bounding box"
    )
    bbox: list[float | None] | None = strawberry.field(
        description="NE and SW corners of the bounding box for this area"
    )
    left_right_index: int | None = strawberry.field(
        description="Left-to-right sorting index.  Undefined or -1 or unsorted area."
    )
    mp_id: str = strawberry.field(description="Mountainproject ID (if associated)")
    area_id: strawberry.ID
    area_id: strawberry.ID
    polygon: list[list[float | None] | None] | None = strawberry.field(
        description="Array of the polygon vertices (convex hull) containing child areas."
    )


@strawberry.type(
    description="Aggregations of data about this area, its children and its climbs."
)
class AggregateType:
    by_grade: list[CountByGroupType | None] | None = strawberry.field(
        description="Sums of climbs grouped by arbitrary grade"
    )
    by_discipline: CountByDisciplineType | None = strawberry.field(
        description="Sums of climbs grouped by discipline"
    )
    by_grade_band: CountByGradeBand | None = strawberry.field(
        description="Sums of climbs grouped by grade band (Rough adjective difficulty)"
    )


@strawberry.type
class CountByDisciplineType:
    trad: DisciplineStatsType | None
    sport: DisciplineStatsType | None
    bouldering: DisciplineStatsType | None
    boulder: DisciplineStatsType | None
    deepwatersolo: DisciplineStatsType | None
    alpine: DisciplineStatsType | None
    snow: DisciplineStatsType | None
    ice: DisciplineStatsType | None
    mixed: DisciplineStatsType | None
    aid: DisciplineStatsType | None
    tr: DisciplineStatsType | None


@strawberry.type
class DisciplineStatsType:
    total: int
    bands: CountByGradeBand


@strawberry.type
class CountByGroupType:
    count: int | None
    label: str | None


@strawberry.type
class CountByGradeBand:
    unknown: int | None
    beginner: int | None
    intermediate: int | None
    advanced: int | None
    expert: int | None


@strawberry.type
class AreaContent:
    description: str | None
    area_location: str | None


@strawberry.input
class Point:
    lat: float | None
    lng: float | None


@strawberry.input
class SearchWithinFilter:
    bbox: list[float | None] | None
    zoom: float | None


@strawberry.input
class Sort:
    area_name: int | None
    density: int | None
    total_climbs: int | None


@strawberry.input
class Filter:
    area_name: AreaFilter | None
    leaf_status: LeafFilter | None
    path_tokens: PathFilter | None
    field_compare: list[ComparisonFilter | None] | None


@strawberry.enum
class Field(Enum):
    density = "density"
    totalClimbs = "totalClimbs"


@strawberry.enum
class CompareType(Enum):
    lt = "lt"
    gt = "gt"
    eq = "eq"


@strawberry.input
class ComparisonFilter:
    field: Field | None
    num: float | None
    comparison: CompareType | None


@strawberry.input
class PathFilter:
    tokens: list[str | None]
    exact_match: bool | None
    size: int | None


@strawberry.input
class AreaFilter:
    match: str
    exact_match: bool | None


@strawberry.input
class LeafFilter:
    is_leaf: bool


@strawberry.type
class Stats:
    total_climbs: int
    total_crags: int


@strawberry.type
class CragsNear:
    _id: strawberry.ID
    place_id: str
    count: int
    crags: list[Area | None] | None


@strawberry.type(description="A climbing area, wall or crag")
class Organization:
    id: strawberry.ID
    org_type: str = strawberry.field(
        description="""
Type of organization. Currently we only support local climbing organizations, which
are associated with certain climbing areas. In future there may be advocacy groups
like the Access Fund or interest groups like the American Alpine Club that are not
associated with any specific climbing areas.
"""
    )
    org_id: MUUID = strawberry.field(
        description="We use orgId for identification of organizations. The id field is used in internal database relations."
    )
    associated_area_ids: list[MUUID | None] | None
    excluded_area_ids: list[MUUID | None] | None
    display_name: str = strawberry.field(
        description="Name of organization to be displayed on the site."
    )
    content: OrganizationContent | None
    created_at: date | None
    created_by: MUUID | None
    updated_at: date | None
    updated_by: MUUID | None


@strawberry.type
class OrganizationContent:
    website: str | None
    email: str | None
    donation_link: str | None
    instagram_link: str | None
    facebook_link: str | None
    hardware_report_link: str | None
    description: str | None


@strawberry.input
class OrgSort:
    display_name: int | None
    updated_at: int | None


@strawberry.input
class OrgFilter:
    display_name: DisplayNameFilter | None
    associated_area_ids: AssociatedAreaIdsFilter | None
    excluded_area_ids: ExcludedAreaIdsFilter | None


@strawberry.input
class DisplayNameFilter:
    match: str
    exact_match: bool | None


@strawberry.input(
    description="Filter for organizations that are associated with an area."
)
class AssociatedAreaIdsFilter:
    includes: list[MUUID | None] | None


@strawberry.input(
    description="Filter for organizations that have not excluded themselves from an area."
)
class ExcludedAreaIdsFilter:
    excludes: list[MUUID | None] | None


JSONObject = strawberry.scalar(
    NewType("JSONObject", object),
    description="The `JSONObject` scalar type represents JSON objects as specified by [ECMA-404](http://www.ecma-international.org/publications/files/ECMA-ST/ECMA-404.pdf).",
    serialize=lambda v: v,
    parse_value=lambda v: v,
)


@strawberry.type
class Mutation:
    add_media_objects: list[MediaWithTags | None] | None = strawberry.field(
        description="Add one or more media objects. Each media object may contain one tag."
    )
    delete_media_object: bool = strawberry.field(description="Delete one media object.")
    add_entity_tag: EntityTag = strawberry.field(
        description="""
Add an entity tag to a media.  Calling this function with the same
mediaId, entityUuid, and entityType will update the topo data.
"""
    )
    remove_entity_tag: bool = strawberry.field(
        description="Remove an entity tag from a media."
    )
    add_area: Area | None = strawberry.field(description="Add an area")
    update_area: Area | None = strawberry.field(description="Update area attributes")
    set_destination_flag: Area | None = strawberry.field(
        description="Set area destination flag"
    )
    remove_area: Area | None = strawberry.field(description="Remove an area")
    update_areas_sorting_order: list[strawberry.ID | None] | None = strawberry.field(
        description="Update area sorting order in bulk"
    )
    bulk_import_areas: BulkImportResult | None = strawberry.field(
        description="""
Add or update an area tree in bulk, including climbs (and their pitches).
You can start at any point in the tree given a valid parent area with its uuid.
If starting at the root level, the `countryCode` must be provided.
"""
    )
    add_organization: Organization | None = strawberry.field(
        description="Add an organization"
    )
    update_organization: Organization | None = strawberry.field(
        description="Update organization attributes"
    )
    add_tick: TickType | None = strawberry.field(
        description="""
Adds a tick to the MongoDB

NOTE: climbId is created from the hash function on the backend,
input the MP id into the function to create it, or just search for the climb on open beta

NOTE: source is either MP or OB, which stand for Mountain project and open beta respectively
the database will reject anything else. This allows us to determine where the tick was created
"""
    )
    delete_tick: DeleteSingleTickResult | None = strawberry.field(
        description="Deletes a tick from MongoDB by the _id property created in the database"
    )
    delete_all_ticks: DeleteAllTickResult | None = strawberry.field(
        description="""
Deletes all ticks created by a user by the userId,
mainly a dev feature for while we are working on getting the schema correct
"""
    )
    import_ticks: list[TickType | None] | None = strawberry.field(
        description="""
Imports a users ticks from mountain project, this feature also deletes all ticks previously imported from mountain project
before importing them, allowing users to constantly update their ticks without creating duplicates
"""
    )
    edit_tick: TickType | None
    update_climbs: list[strawberry.ID | None] | None = strawberry.field(
        description="Create or update one or more climbs."
    )
    update_climb: Climb | None = strawberry.field(
        description="Update a single climb by its ID. Unlike updateClimbs, this doesn't require the parent area ID."
    )
    delete_climbs: int | None = strawberry.field(
        description="Delete one or more climbs"
    )
    update_user_profile: bool | None = strawberry.field(
        description="""
Update a user profile or create a new profile if it doesn't exist.
Note:  The email field is required when creating a new profile and
will be ignore in subsequent update calls to prevent users from 
changing their email.  The frontend  calls this API whenever a new user 
logs in; their email therefore should have been verified at this point.
When we support email address change in the future, we will need to 
create a separate update-email mutation to make sure users take the
neccessary steps.
"""
    )


@strawberry.type(
    description="""
User media cursor with pagination support.
See https://graphql.org/learn/pagination/
"""
)
class UserMedia:
    user_uuid: strawberry.ID
    media_connection: MediaConnection


@strawberry.type(
    description="""
Area media cursor with pagination support.
See https://graphql.org/learn/pagination/
"""
)
class AreaMedia:
    area_uuid: strawberry.ID
    media_connection: MediaConnection


@strawberry.type(
    description="""
Climb media cursor with pagination support.
See https://graphql.org/learn/pagination/
"""
)
class ClimbMedia:
    climb_uuid: strawberry.ID
    media_connection: MediaConnection


@strawberry.type(
    description="""
Media connection.
See https://graphql.org/learn/pagination/
"""
)
class MediaConnection:
    edges: list[MediaEdge]
    page_info: PageInfo


@strawberry.type(
    description="""
Media edge.
See https://graphql.org/learn/pagination/
"""
)
class MediaEdge:
    node: MediaWithTags | None = strawberry.field(description="Media object")
    cursor: strawberry.ID = strawberry.field(
        description="Current node cursor.  The frontend can pass this value to the `after` input parameter to fetch the next page."
    )


@strawberry.type
class PageInfo:
    has_next_page: bool = strawberry.field(
        description="True if there are more data after the last cursor."
    )
    total_items: int = strawberry.field(description="Total number of items.")
    end_cursor: str | None = strawberry.field(description="Not yet supported.")


@strawberry.type
class TagsByUser:
    username: str | None
    user_uuid: strawberry.ID
    total: int


@strawberry.type
class AllTimeTags:
    total_media_with_tags: int
    by_users: list[TagsByUser | None]


@strawberry.type
class TagsLeaderboard:
    all_time: AllTimeTags | None


@strawberry.interface(description="Media object metadata")
class IMediaMetadata:
    id: strawberry.ID = strawberry.field(description="Unique id")
    width: int = strawberry.field(description="Width in pixels")
    height: int = strawberry.field(description="Height in pixels")
    format: str = strawberry.field(description="Valid format: jpeg, png, webp, avif")
    upload_time: date = strawberry.field(description="Upload time")
    size: int = strawberry.field(description="File size in bytes")


@strawberry.type(description="All tags by an author")
class MediaByUsers:
    username: str | None
    user_uuid: strawberry.ID
    media_with_tags: list[MediaWithTags | None] | None


@strawberry.type(description="A tag target (an area or a climb)")
class EntityTag:
    id: strawberry.ID
    target_id: strawberry.ID = strawberry.field(description="Area or climb ID")
    climb_name: str | None = strawberry.field(description="Climb name")
    area_name: str = strawberry.field(description="Area name")
    ancestors: str = strawberry.field(description="ancestors name")
    type: int = strawberry.field(description="Target type: 0: climb, 1: area")
    lng: float = strawberry.field(description="Longitude")
    lat: float = strawberry.field(description="Latitude")
    topo_data: JSONObject | None = strawberry.field(description="Topo data")


@strawberry.input
class NewMediaObjectInput:
    user_uuid: strawberry.ID
    width: int
    height: int
    format: str
    size: int
    media_url: str
    entity_tag: EmbeddedEntityInput | None


@strawberry.input
class EmbeddedEntityInput:
    entity_id: strawberry.ID = strawberry.field(
        description="What this tag is pointing to (a climb/area)"
    )
    entity_type: int = strawberry.field(description="0: climb, 1: area")


@strawberry.input(description="Input parameters for querying a single media object")
class MediaInput:
    id: strawberry.ID


@strawberry.input(description="Input parameters for creating a new tag")
class MediaEntityTagInput:
    media_id: strawberry.ID = strawberry.field(description="Target media id")
    entity_id: strawberry.ID = strawberry.field(
        description="What this tag is pointing to (a climb/area)"
    )
    entity_type: int = strawberry.field(description="0: climb, 1: area")
    topo_data: JSONObject | None = strawberry.field(description="Optional topo data")


@strawberry.input(description="Input parameters for deleting a tag")
class EntityTagDeleteInput:
    media_id: strawberry.ID
    tag_id: strawberry.ID


@strawberry.input(description="Input parameters for deleting a media")
class MediaDeleteInput:
    media_id: strawberry.ID


@strawberry.input(description="Input parameters for user media queries.")
class UserMediaInput:
    user_uuid: strawberry.ID = strawberry.field(
        description="User UUID.  Ex: a0ca9ebb-aa3b-4bb0-8ddd-7c8b2ed228a5"
    )
    max_files: int | None = strawberry.field(
        description="Max number of objects return.  Ignore when using with pagination query."
    )
    first: int | None = strawberry.field(
        description="Number of objects per page (Default = 6)."
    )
    after: strawberry.ID | None = strawberry.field(
        description="Returning page data after this cursor (exclusive).  Return the first page if omitted."
    )


@strawberry.input(description="Input parameters for area and climb media queries.")
class AreaMediaInput:
    area_uuid: strawberry.ID = strawberry.field(
        description="Area UUID   Ex: 5f5b4b4b-0b3b-4b3b-8b3b-7b3b2b3b2b3b"
    )
    max_files: int | None = strawberry.field(
        description="Max number of objects return.  Ignore when using with pagination query."
    )
    first: int | None = strawberry.field(
        description="Number of objects per page (Default = 6)."
    )
    after: strawberry.ID | None = strawberry.field(
        description="Returning page data after this cursor (exclusive).  Return the first page if omitted."
    )


@strawberry.input(description="Input parameters for climb media queries.")
class ClimbMediaInput:
    climb_uuid: strawberry.ID = strawberry.field(
        description="Climb UUID   Ex: 5f5b4b4b-0b3b-4b3b-8b3b-7b3b2b3b2b3b"
    )
    max_files: int | None = strawberry.field(
        description="Max number of objects return.  Ignore when using with pagination query."
    )
    first: int | None = strawberry.field(
        description="Number of objects per page (Default = 6)."
    )
    after: strawberry.ID | None = strawberry.field(
        description="Returning page data after this cursor (exclusive).  Return the first page if omitted."
    )


@strawberry.input
class MediaForFeedInput:
    max_users: int | None
    max_files: int | None


@strawberry.input
class DestinationFlagInput:
    id: strawberry.ID
    flag: bool


@strawberry.input
class CountryInput:
    alpha3_iso_code: str | None


@strawberry.input
class AreaInput:
    name: str
    parent_uuid: strawberry.ID | None
    country_code: str | None
    is_destination: bool | None
    is_leaf: bool | None
    is_boulder: bool | None
    experimental_author: ExperimentalAuthorType | None


@strawberry.input(
    description="Bulk input for adding or updating areas, climbs, and pitches."
)
class BulkImportInput:
    areas: list[BulkImportAreaInput | None]


@strawberry.input(
    description="""
Bulk input for adding or updating areas.
Provide either a `uuid` to UPDATE an existing area, or `areaName` to ADD a new area.
"""
)
class BulkImportAreaInput:
    uuid: strawberry.ID | None = strawberry.field(description="The area UUID")
    area_name: str | None = strawberry.field(
        description="The name of the new area (or, if provided together with a uuid, the updated name of the area)"
    )
    description: str | None = strawberry.field(
        description="The name that this area is commonly identified by within the climbing community."
    )
    country_code: str | None = strawberry.field(
        description="Only relevant for the first level of areas (i. e. USA -> Utah). Must be ISO 3166-1 Alpha-3 country code (e. g. ‘USA’)."
    )
    grade_context: str | None = strawberry.field(
        description="The grading system used for climbing/bouldering in the area. Inherits from parent node if current node does not have one. UIAA = UIAA/font, US = yds/vscale, FR = french/font (see https://github.com/OpenBeta/openbeta-graphql/blob/9c517329db079c922fe7f092a78b658cb295e158/src/GradeUtils.ts#L40.)"
    )
    left_right_index: int | None = strawberry.field(
        description="The sorting index of the area. Defaults to -1 if not provided."
    )
    lng: float | None = strawberry.field(
        description="Longitude coordinate of the area, using the WGS 84 reference system."
    )
    lat: float | None = strawberry.field(
        description="Latitude coordinate of the area, using the WGS 84 reference system."
    )
    bbox: list[float | None] | None = strawberry.field(
        description="An optional bounding box that can be displayed on maps, using GeoJSON bbox (see https://datatracker.ietf.org/doc/html/rfc7946#section-5)."
    )
    children: list[BulkImportAreaInput | None] | None = strawberry.field(
        description="A list of child areas. Can be deeply nested."
    )
    climbs: list[BulkImportClimbInput | None] | None = strawberry.field(
        description="""
A list of climbs that are directly associated with this area.
An area that has climbs cannot have child areas and automatically becomes a leaf node.
"""
    )


@strawberry.input(
    description="""
Bulk input for adding or updating climbs (and pitches) within an area.
Either define `uuid` or `name` to indicate whether to add or update a climb.
Provide a `uuid` to UPDATE a climb, and `name` to ADD a new climb.
Make sure to update all climbs if the leftRightIndex of a climb is updated.
"""
)
class BulkImportClimbInput:
    uuid: strawberry.ID | None = strawberry.field(description="The climb UUID")
    name: str | None = strawberry.field(
        description="The name that this climb is commonly identified by (or if provided together with a uuid, the updated name of the climb)."
    )
    grade: str = strawberry.field(
        description="The difficulty grade of the climb. Must be coherent with the area's gradeContext. I. e. gradeContext = 'US' requires denomination in yds/vscale (climbing/bouldering), so '5.11'/'V14', 'FR' would be french/font '9c+'/'9a', 'UIIA' would be uiaa/font '9+'/'9a'. (see https://github.com/OpenBeta/sandbag)."
    )
    disciplines: DisciplineType = strawberry.field(
        description='Object of applicable disciplines (e.g. { "trad": true }). Options: trad, sport, bouldering, deepwatersolo, alpine, ice, mixed, aid, tr (= toprope). Can be combined.'
    )
    safety: SafetyEnum | None = strawberry.field(
        description="The safety rating of a climb based on US movie ratings (see https://github.com/OpenBeta/openbeta-graphql/blob/9c517329db079c922fe7f092a78b658cb295e158/src/graphql/schema/Climb.gql#L177)."
    )
    lng: float | None = strawberry.field(
        description="Longitude coordinate of the climb, using the WGS 84 reference system."
    )
    lat: float | None = strawberry.field(
        description="Latitude coordinate of the climb, using the WGS 84 reference system."
    )
    left_right_index: int | None = strawberry.field(
        description="A numeric index used for sorting climbs from left to right (of a wall)."
    )
    description: str | None = strawberry.field(
        description="The description of this climb, this is the main text field for this climb. This contains beta, visual descriptors, and any other information useful to identifying and attempting the climb."
    )
    location: str | None = strawberry.field(
        description="The location of the climb, e.g. 'The first climb on the left, entry directly behind the tree'."
    )
    protection: str | None = strawberry.field(
        description="The protection of the climb, e.g. 'Long run out to the first bolt'."
    )
    fa: str | None = strawberry.field(
        description="The first ascent information of the climb. Usually formatted as: name(s) (year)."
    )
    length: int | None = strawberry.field(
        description="Total length in meters if known (-1 otherwise)"
    )
    bolts_count: int | None = strawberry.field(
        description="The number of bolts (fixed anchors) on the climb."
    )
    experimental_author: ExperimentalAuthorType | None = strawberry.field(
        description="The experimental author of the climb."
    )
    pitches: list[BulkImportPitchesInput | None] | None = strawberry.field(
        description="A list of pitches that are directly associated with this climb (applies only to multi-pitch climbs)."
    )


@strawberry.input(
    description="""
Bulk input for adding or updating pitches within a climb.
Provide `id` to UPDATE an existing pitch.
Make sure to update all pitches if the pitchNumber of one pitch is changed.
"""
)
class BulkImportPitchesInput:
    id: strawberry.ID | None = strawberry.field(
        description="The pitch UUID (if provided, the pitch data will be UPDATED)."
    )
    pitch_number: int = strawberry.field(
        description="The number of the pitch in the sequence."
    )
    grade: str = strawberry.field(
        description="The difficulty grade of the pitch (see Climb.grade)."
    )
    disciplines: DisciplineType | None = strawberry.field(
        description="The climbing disciplines applicable to the pitch (see Climb.disciplines)."
    )
    description: str | None = strawberry.field(
        description="The description of the pitch."
    )
    length: int | None = strawberry.field(
        description="The length of the pitch in meters."
    )
    bolts_count: int | None = strawberry.field(
        description="The number of bolts (fixed anchors) on the pitch."
    )


@strawberry.type
class BulkImportResult:
    added_areas: list[Area | None] | None
    updated_areas: list[Area | None] | None
    added_or_updated_climbs: list[Climb | None] | None


@strawberry.input
class RemoveAreaInput:
    uuid: str


@strawberry.input
class AreEditableFieldsInput:
    uuid: str
    area_name: str | None
    is_destination: bool | None
    is_leaf: bool | None
    is_boulder: bool | None
    short_code: str | None
    lat: float | None
    lng: float | None
    description: str | None
    area_location: str | None
    experimental_author: ExperimentalAuthorType | None
    left_right_index: int | None


@strawberry.input(description="Area sorting input param")
class AreaSortingInput:
    area_id: str = strawberry.field(description="Area UUID")
    left_right_index: int = strawberry.field(
        description="Left-to-right sorting index. The backend enforces uniqueness for value >= 0.  Use -1 to indicate unsorted order."
    )


@strawberry.input
class AddOrganizationInput:
    display_name: str
    org_type: str
    associated_area_ids: list[MUUID | None] | None
    excluded_area_ids: list[MUUID | None] | None
    website: str | None
    email: str | None
    donation_link: str | None
    instagram_link: str | None
    facebook_link: str | None
    hardware_report_link: str | None
    description: str | None


@strawberry.input
class OrganizationEditableFieldsInput:
    org_id: MUUID
    associated_area_ids: list[MUUID | None] | None
    excluded_area_ids: list[MUUID | None] | None
    display_name: str | None
    website: str | None
    email: str | None
    donation_link: str | None
    instagram_link: str | None
    facebook_link: str | None
    hardware_report_link: str | None
    description: str | None


@strawberry.type(
    description="""
This is our tick type, containing the name, notes climbId,
etc of the ticked climb NOTE: source must either be MP or OB
which stand for Mountain Project, or Open Beta respectively
"""
)
class TickType:
    _id: strawberry.ID | None
    user_id: str | None = strawberry.field(
        description="User that this tick belongs to "
    )
    name: str | None = strawberry.field(
        description="""
The name of this climb.

When the tick is imported from an external data source, there is no relational guarentee,
and as such we need this field filled out to be able to display the name of the climb.

Native ticks may have this field enforced against the climb that it relates to.
If the name changes in its related climb document, the value stored here may be back-updated
to reflect the new name.
"""
    )
    notes: str | None = strawberry.field(
        description="""
freeform text field that a user fills out as commentary on this tick. This unstructured data
is one of the most important ones on the tick, as users may give their human opinion on the
climb attempt that they made.

Sandbagged, Chipped, bad conditions, may all be examples of notes that a user may submit to accompany
the tick.
"""
    )
    climb_id: str | None = strawberry.field(
        description="""
Which climb is ascociated with this tick? There is weak-relationship between this ID
and a climb document in the climbs collection. This is because we support importing
climbs from external sources, and we may not have a climb document for every climb

When source is OpenBeta, this can be understood as a foreign key to the climbs collection uuid.
"""
    )
    style: TickStyle | None = strawberry.field(
        description="""
Arbitrary string that represents the style of the climb.
Lead, toprope, bouldering, would be examples of values you might find here.
If this is a native tick, you can enforce updated values here by referencing
the climb document (climbId -> climbs:uuid)
"""
    )
    attempt_type: TickAttemptType | None = strawberry.field(
        description="""
Describe the type of successful attempt that was made here.
Attempt, Flash, Redpoint, Onsight, would be examples of values you might find here.
This is again a free-form field. Data of practically any descriptive nature may find
itself here.
"""
    )
    date_climbed: date | None = strawberry.field(
        description="""
Not the same as date created. Ticks can be back-filled by the user, and do
not need to be logged at the time that the tick is created inside the mongo
database.
This is a string because we do not enforce any particular date format at this time.
"""
    )
    grade: str | None = strawberry.field(
        description="""
What grade is this tick ascociated with?
This exists in the tick document both for easy-fetching and to ensure
proper operation when importing ticks for entities that cannot be located
within OpenBeta's database.
"""
    )
    source: TickSource | None
    user: UserPublicProfile = strawberry.field(description="User public profile")
    climb: Climb | None = strawberry.field(
        description="The climb associated with this tick. Null when the climb doesn't exist in our database."
    )


@strawberry.enum
class TickSource(Enum):
    OB = "OB"
    MP = "MP"


@strawberry.enum
class TickAttemptType(Enum):
    Onsight = "Onsight"
    Flash = "Flash"
    Pinkpoint = "Pinkpoint"
    Frenchfree = "Frenchfree"
    Attempt = "Attempt"
    Send = "Send"
    Redpoint = "Redpoint"
    Repeat = "Repeat"


@strawberry.enum
class TickStyle(Enum):
    Lead = "Lead"
    Solo = "Solo"
    TR = "TR"
    Follow = "Follow"
    Aid = "Aid"
    Boulder = "Boulder"


@strawberry.input(
    description="""
This is our tick type input, containing the name,
notes climbId, etc of the ticked climb, all fields are required

NOTE: source must either be MP or OB which stand for Mountain Project, or Open Beta respectively
"""
)
class Tick:
    name: str
    notes: str | None
    climb_id: str
    user_id: str
    style: TickStyle | None
    attempt_type: TickAttemptType | None
    date_climbed: date
    grade: str | None
    source: TickSource


@strawberry.input(
    description="Takes in the MongoId and a tick object to replace the old tick object with"
)
class TickFilter:
    _id: strawberry.ID
    updated_tick: Tick | None


@strawberry.type
class DeleteSingleTickResult:
    _id: strawberry.ID
    removed: bool


@strawberry.type
class DeleteAllTickResult:
    removed: bool
    deleted_count: int | None


@strawberry.input
class AllHistoryFilter:
    uuid_list: list[strawberry.ID | None] | None
    user_uuid: strawberry.ID | None
    from_date: date | None
    to_date: date | None
    limit: int | None
    offset: int | None


@strawberry.input
class AreaHistoryFilter:
    area_id: strawberry.ID | None
    limit: int | None
    offset: int | None


@strawberry.input
class OrganizationHistoryFilter:
    org_id: MUUID | None
    limit: int | None
    offset: int | None


@strawberry.type
class UpdateDescription:
    updated_fields: list[str | None] | None


@strawberry.type
class Change:
    change_id: strawberry.ID
    db_op: str
    full_document: Document | None
    update_description: UpdateDescription | None


Document = Annotated[Area | Climb | Organization, strawberry.union(name="Document")]


@strawberry.type
class History:
    id: strawberry.ID
    edited_by: strawberry.ID
    edited_by_user: str | None
    operation: str
    created_at: date
    changes: list[Change | None] | None


@strawberry.type(description="Author metadata")
class AuthorMetadata:
    created_at: date | None
    created_by: strawberry.ID | None
    created_by_user: str | None
    updated_at: date | None
    updated_by: strawberry.ID | None
    updated_by_user: str | None


@strawberry.input
class DeleteManyClimbsInput:
    parent_id: strawberry.ID | None
    id_list: list[strawberry.ID | None] | None


@strawberry.input(description="Create/update climbs input parameter.")
class UpdateClimbsInput:
    parent_id: strawberry.ID = strawberry.field(description="Parent area ID")
    changes: list[SingleClimbChangeInput | None] | None = strawberry.field(
        description="Array of change records"
    )


@strawberry.input(
    description="Climb change record.  If the climb ID is omitted or does not exist in the database, a new climb will be created."
)
class SingleClimbChangeInput:
    id: strawberry.ID | None = strawberry.field(description="Climb UUID")
    name: str | None
    disciplines: DisciplineType | None
    grade: str | None
    left_right_index: int | None
    description: str | None
    location: str | None
    protection: str | None
    fa: str | None = strawberry.field(description="Legacy FA data")
    length: int | None = strawberry.field(description="Length in meters")
    bolts_count: int | None = strawberry.field(description="Number of fixed anchors")
    pitches: list[PitchInput | None] | None = strawberry.field(
        description="List of Pitch objects representing individual pitches of a multi-pitch climb"
    )
    experimental_author: ExperimentalAuthorType | None


@strawberry.input(
    description="Input for updating a single climb by its ID. The climb must already exist."
)
class SingleClimbInput:
    id: strawberry.ID = strawberry.field(description="Climb UUID (required)")
    name: str | None
    disciplines: DisciplineType | None
    grade: str | None
    left_right_index: int | None
    description: str | None
    location: str | None
    protection: str | None
    fa: str | None = strawberry.field(description="Legacy FA data")
    length: int | None = strawberry.field(description="Length in meters")
    bolts_count: int | None = strawberry.field(description="Number of fixed anchors")
    pitches: list[PitchInput | None] | None = strawberry.field(
        description="List of Pitch objects representing individual pitches of a multi-pitch climb"
    )
    experimental_author: ExperimentalAuthorType | None


@strawberry.input
class GradeTypeInput:
    vscale: str | None
    yds: str | None
    ewbank: str | None
    french: str | None
    brazilian_crux: str | None
    font: str | None
    uiaa: str | None


@strawberry.input
class PitchInput:
    id: strawberry.ID
    parent_id: strawberry.ID
    pitch_number: int
    grades: GradeTypeInput | None
    disciplines: DisciplineType | None


@strawberry.input
class DisciplineType:
    trad: bool | None
    sport: bool | None
    bouldering: bool | None
    deepwatersolo: bool | None
    alpine: bool | None
    snow: bool | None
    ice: bool | None
    mixed: bool | None
    aid: bool | None
    tr: bool | None


@strawberry.input
class ExperimentalAuthorType:
    display_name: str
    url: str


@strawberry.input(description="Input for adding a new tag input.")
class AddTagInput:
    media_url: str
    media_uuid: strawberry.ID
    destination_id: strawberry.ID
    destination_type: int


@strawberry.type
class AddTagResponse:
    tag_id: strawberry.ID | None


@strawberry.input
class RemoveTagInput:
    tag_id: strawberry.ID


@strawberry.type
class RemoveTagResponse:
    num_deleted: str | None


@strawberry.input
class GetTagInput:
    tag_ids: list[strawberry.ID | None]


@strawberry.type
class GetTagResponse:
    tag: list[Tag | None] | None


@strawberry.type(
    description="Tags are what link a post & photo to climb(s) and area(s). XMedia contains an array of TagIds."
)
class Tag:
    _id: strawberry.ID | None
    media_url: str
    media_uuid: strawberry.ID
    destination_id: strawberry.ID
    destination_type: int


@strawberry.input(
    description="""
Users can be principally identified either by their username or by their user id.
There is reason to prefer the latter over the former - usernames can be changed, and
in any scenario where you might be caching or trying to produce a permanent resource
reference you will want to prefer the uuid over the username.
"""
)
class LocateUserBy:
    username: str | None
    user_uuid: strawberry.ID | None


@strawberry.input
class UsernameInput:
    username: str


@strawberry.input
class UserIDInput:
    user_uuid: strawberry.ID


@strawberry.input
class UserProfileInput:
    user_uuid: strawberry.ID
    username: str | None
    display_name: str | None
    bio: str | None
    website: str | None
    email: str | None
    avatar: str | None


@strawberry.type(description="Username detail object")
class UsernameDetail:
    user_uuid: strawberry.ID
    username: str | None
    last_updated: date | None


@strawberry.type
class UserPublicPage:
    profile: UserPublicProfile | None
    media: UserMedia | None


@strawberry.type
class UserPublicProfile:
    user_uuid: strawberry.ID
    username: str
    display_name: str | None
    bio: str | None
    website: str | None
    avatar: str | None


schema = strawberry.Schema(query=Query, mutation=Mutation)


@strawberry.type(description="Represent a media object")
class MediaWithTags(IMediaMetadata):
    id: strawberry.ID
    username: str | None
    user: UserPublicProfile | None
    media_url: str
    width: int
    height: int
    format: str
    upload_time: date
    size: int
    entity_tags: list[EntityTag | None] | None
