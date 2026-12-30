from typing import TypeVar

from schemas.common import PaginationMetadata, PaginatedResponse

T = TypeVar("T")


def build_paginated_response(
    data: list[T],
    total: int,
    page: int,
    page_size: int
) -> PaginatedResponse[T]:

    total_pages = (total + page_size - 1) // page_size

    pagination = PaginationMetadata(
        page=page,
        page_size=page_size,
        total_items=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1
    )

    return PaginatedResponse[T](
        data=data,
        pagination=pagination
    )