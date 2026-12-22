# SPDX-License-Identifier: AGPL-3.0-only
# SPDX-FileCopyrightText: 2026 Ricardo M. P. da Silva
#
# This file is part of FileCrunch.
# See the LICENSE file for the full license details.

"""Tests for io.storage data repository behavior."""

# pylint: disable=missing-function-docstring
# pylint: disable=missing-class-docstring
# pylint: disable=redefined-outer-name
# pylint: disable=too-few-public-methods

from pathlib import Path

import pytest
from pydantic import BaseModel, ConfigDict
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from filecrunch.io.storage import DataBaseSchema, DataRepo, setup_database


class DemoModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str


class DemoTable(DataBaseSchema):
    __tablename__ = "demo"
    name: Mapped[str] = mapped_column(String)


@pytest.fixture
def data_repo(tmp_path: Path) -> DataRepo[DemoModel]:
    engine = setup_database(tmp_path)
    return DataRepo(engine=engine, model_cls=DemoModel, table_cls=DemoTable)


def test_upsert_inserts_and_updates_same_fid(data_repo: DataRepo[DemoModel]) -> None:
    file_id = "abc123"

    assert data_repo.load(file_id) is None

    data_repo.upsert(file_id, DemoModel(name="first"))
    assert data_repo.load(file_id) == DemoModel(name="first")

    data_repo.upsert(file_id, DemoModel(name="second"))
    assert data_repo.load(file_id) == DemoModel(name="second")
    assert data_repo.ids() == {file_id}
