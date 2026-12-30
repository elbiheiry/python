from fastapi import APIRouter, Depends
from core.dependencies import get_current_user
from schemas.common import PaginatedResponse
from core.dependencies import get_post_service
from interfaces.post_service_interface import IPostService

from fastapi import Query

from schemas.post import PostCreate, PostUpdate, PostResponse


router = APIRouter(
    dependencies=[Depends(get_current_user)]
)


@router.post("", response_model=PostResponse, status_code=201)
def create_post(
    post: PostCreate,
    service: IPostService = Depends(get_post_service)
):
    return service.create_post(post)


@router.get("", response_model=PaginatedResponse[PostResponse])
def get_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: IPostService = Depends(get_post_service)
):
    return service.get_posts(page, page_size)


@router.get("/search", response_model=PaginatedResponse[PostResponse])
def search_posts(
    title: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: IPostService = Depends(get_post_service)
):
    return service.search_posts(title, page, page_size)


@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    service: IPostService = Depends(get_post_service)
):
    return service.get_post(post_id)

@router.get("/{post_id}/author", response_model=PostResponse)
def get_post_with_author(
    post_id: int,
    service: IPostService = Depends(get_post_service)
):
    return service.get_post_with_author(post_id)


@router.patch("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post: PostUpdate,
    service: IPostService = Depends(get_post_service)
):
    return service.update_post(post_id, post)


@router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    service: IPostService = Depends(get_post_service)
):
    service.delete_post(post_id)
    return None