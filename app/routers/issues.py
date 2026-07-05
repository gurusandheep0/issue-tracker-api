from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession, selectinload

from ..database import get_db
from ..dependencies import current_user
from ..models import Activity, Issue, IssueStatus, Priority, User
from ..schemas import IssueCreate, IssueDetail, IssueOut, IssueUpdate


router = APIRouter(prefix="/issues", tags=["issues"])


def get_issue_or_404(issue_id: int, db: DBSession) -> Issue:
    issue = db.scalar(
        select(Issue).options(selectinload(Issue.activities).selectinload(Activity.actor))
        .where(Issue.id == issue_id)
    )
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue


def validate_assignee(assignee_id: int | None, db: DBSession) -> None:
    if assignee_id is not None and db.get(User, assignee_id) is None:
        raise HTTPException(status_code=422, detail="Assignee does not exist")


@router.post("", response_model=IssueOut, status_code=status.HTTP_201_CREATED)
async def create_issue(payload: IssueCreate, user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    validate_assignee(payload.assignee_id, db)
    issue = Issue(title=payload.title.strip(), description=payload.description.strip(),
                  priority=payload.priority.value, assignee_id=payload.assignee_id, reporter_id=user.id)
    db.add(issue)
    db.flush()
    db.add(Activity(issue_id=issue.id, actor_id=user.id, action="created", details="Issue created"))
    db.commit()
    db.refresh(issue)
    return issue


@router.get("", response_model=list[IssueOut])
async def list_issues(
    issue_status: IssueStatus | None = Query(default=None, alias="status"),
    priority: Priority | None = None,
    assignee_id: int | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    _: User = Depends(current_user),
    db: DBSession = Depends(get_db),
):
    query = select(Issue).order_by(Issue.created_at.desc()).offset(offset).limit(limit)
    if issue_status:
        query = query.where(Issue.status == issue_status.value)
    if priority:
        query = query.where(Issue.priority == priority.value)
    if assignee_id:
        query = query.where(Issue.assignee_id == assignee_id)
    return list(db.scalars(query).all())


@router.get("/{issue_id}", response_model=IssueDetail)
async def get_issue(issue_id: int, _: User = Depends(current_user), db: DBSession = Depends(get_db)):
    return get_issue_or_404(issue_id, db)


@router.patch("/{issue_id}", response_model=IssueOut)
async def update_issue(payload: IssueUpdate, issue_id: int, user: User = Depends(current_user), db: DBSession = Depends(get_db)):
    issue = get_issue_or_404(issue_id, db)
    changes = payload.model_dump(exclude_unset=True)
    if "assignee_id" in changes:
        validate_assignee(changes["assignee_id"], db)
    changed_fields: list[str] = []
    for field, value in changes.items():
        value = value.value if hasattr(value, "value") else value
        if getattr(issue, field) != value:
            setattr(issue, field, value.strip() if isinstance(value, str) else value)
            changed_fields.append(field)
    if changed_fields:
        db.add(Activity(issue_id=issue.id, actor_id=user.id, action="updated",
                        details=f"Changed: {', '.join(changed_fields)}"))
        db.commit()
        db.refresh(issue)
    return issue
