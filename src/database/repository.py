from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.database.models import DatasetBatch, Product, Review
from src.database.connection import SessionLocal

def create_dataset_batch(
    session: Session,
    file_name: str
) -> DatasetBatch:

    batch = DatasetBatch(
        file_name=file_name,
        review_count=0
    )

    session.add(batch)
    session.flush()

    return batch

def get_or_create_product(
    session: Session,
    external_product_id: str,
    source: str,
    name: str | None = None
) -> Product:

    statement = select(Product).where(
        Product.external_product_id == external_product_id,
        Product.source == source
    )

    product = session.scalar(statement)

    if product is not None:
        return product

    product = Product(
        external_product_id=external_product_id,
        source=source,
        name=name
    )

    session.add(product)
    session.flush()

    return product

def create_review(
    session: Session,
    batch_id: int,
    review_text: str,
    rating: float,
    product_id: int | None = None,
    external_review_id: str | None = None
) -> Review:

    review = Review(
        batch_id=batch_id,
        review_text=review_text,
        rating=rating,
        product_id=product_id,
        external_review_id=external_review_id
    )

    session.add(review)
    session.flush()

    return review

def update_batch_review_count(
    session: Session,
    batch: DatasetBatch
) -> int:

    statement = select(func.count(Review.id)).where(
        Review.batch_id == batch.id
    )

    count = session.scalar(statement)

    batch.review_count = count
    session.flush()

    return count

def save_dataset(
    file_name: str,
    source: str,
    reviews: list[dict]
) -> int:

    if not reviews:
        raise ValueError("Dataset contains no reviews.")

    with SessionLocal.begin() as session:
        batch = create_dataset_batch(session, file_name)

        for row in reviews:
            product_id = None

            if row.get("external_product_id"):
                product = get_or_create_product(
                    session,
                    row["external_product_id"],
                    source,
                    row.get("product_name")
                )
                product_id = product.id

            create_review(
                session,
                batch_id=batch.id,
                review_text=row["review_text"],
                rating=row["rating"],
                product_id=product_id,
                external_review_id=row.get("external_review_id")
            )

        update_batch_review_count(session, batch)

        batch_id = batch.id

    return batch_id