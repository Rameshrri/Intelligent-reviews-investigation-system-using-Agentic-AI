from datetime import datetime
from sqlalchemy import (
    DateTime, Integer, Text, UniqueConstraint,
    ForeignKey, Float, CheckConstraint, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class DatasetBatch(Base):
    __tablename__ = "dataset_batches"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    file_name: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    review_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint(
            "source",
            "external_product_id",
            name="uq_product_source_external_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    external_product_id: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    source: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    name: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="ck_review_rating_range"
        ),
        UniqueConstraint(
            "batch_id",
            "external_review_id",
            name="uq_review_batch_external_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    batch_id: Mapped[int] = mapped_column(
        ForeignKey("dataset_batches.id"),
        nullable=False
    )

    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id"),
        nullable=True
    )

    external_review_id: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    review_text: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    rating: Mapped[float] = mapped_column(
        Float, nullable=False
    )