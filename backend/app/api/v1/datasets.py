
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.permissions import (
    get_current_membership,
    require_roles,
)
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.schemas.dataset import DatasetResponse
from backend.app.services.dataset_service import (
    create_dataset,
    get_dataset_by_id,
    get_project_datasets,
)
from backend.app.services.dataset_storage import (
    create_dataset_storage_file,
    delete_dataset_file,
)
from backend.app.services.dataset_validation import validate_dataset_file
from backend.app.services.project_service import get_project_by_id


router = APIRouter()


@router.post(
    "/organizations/{organization_id}/projects/{project_id}/datasets",
    response_model=DatasetResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_project_dataset(
    organization_id: UUID,
    project_id: UUID,
    name: str = Form(..., min_length=2, max_length=150),
    file: UploadFile = File(...),
    membership: OrganizationMembership = Depends(
        require_roles(
            OrganizationRole.OWNER,
            OrganizationRole.ADMIN,
            OrganizationRole.ANALYST,
        )
    ),
    db: Session = Depends(get_db),
):
    project = get_project_by_id(
        db=db,
        organization_id=organization_id,
        project_id=project_id,
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    filename = file.filename or ""

    try:
        file_format = validate_dataset_file(
            filename=filename,
            file_size_bytes=1,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    storage_key, file_path = create_dataset_storage_file(
        file_format.value
    )

    file_size_bytes = 0
    max_size_bytes = settings.max_dataset_size_mb * 1024 * 1024

    try:
        with file_path.open("wb") as stored_file:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size_bytes += len(chunk)

                if file_size_bytes > max_size_bytes:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=(
                            f"File exceeds the maximum allowed size of "
                            f"{settings.max_dataset_size_mb} MB."
                        ),
                    )

                stored_file.write(chunk)

        with file_path.open("rb") as stored_file:
            file_header = stored_file.read(8)

        file_format = validate_dataset_file(
            filename=filename,
            file_size_bytes=file_size_bytes,
            file_header=file_header,
            file_path=file_path,
        )

        return create_dataset(
            db=db,
            project_id=project_id,
            name=name,
            original_filename=filename,
            file_format=file_format,
            file_path=file_path,
            file_size_bytes=file_size_bytes,
        )

    except HTTPException:
        delete_dataset_file(storage_key)
        raise

    except ValueError as exc:
        delete_dataset_file(storage_key)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        delete_dataset_file(storage_key)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Dataset upload failed.",
        ) from exc

    finally:
        await file.close()


@router.get(
    "/organizations/{organization_id}/projects/{project_id}/datasets",
    response_model=list[DatasetResponse],
)
def list_project_datasets(
    organization_id: UUID,
    project_id: UUID,
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
    db: Session = Depends(get_db),
):
    project = get_project_by_id(
        db=db,
        organization_id=organization_id,
        project_id=project_id,
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    return get_project_datasets(
        db=db,
        project_id=project_id,
    )


@router.get(
    "/organizations/{organization_id}/projects/{project_id}/datasets/{dataset_id}",
    response_model=DatasetResponse,
)
def retrieve_project_dataset(
    organization_id: UUID,
    project_id: UUID,
    dataset_id: UUID,
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
    db: Session = Depends(get_db),
):
    project = get_project_by_id(
        db=db,
        organization_id=organization_id,
        project_id=project_id,
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    dataset = get_dataset_by_id(
        db=db,
        project_id=project_id,
        dataset_id=dataset_id,
    )

    if dataset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found.",
        )

    return dataset