# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
import logging
from abc import ABC, abstractmethod
from functools import partial
from typing import Any, Optional

from flask_appbuilder.security.sqla.models import User

from superset.commands.utils import compute_owner_list, populate_owner_list

logger = logging.getLogger(__name__)


class BaseCommand(ABC):
    """
    Base class for all Command like Superset Logic objects
    """

    @abstractmethod
    def run(self) -> Any:
        """
        Run executes the command. Can raise command exceptions
        :raises: CommandException
        """

    @abstractmethod
    def validate(self) -> None:
        """
        Validate is normally called by run to validate data.
        Will raise exception if validation fails
        :raises: CommandException
        """


class BaseDeleteCommand(BaseCommand):
    """Generic bulk-delete command.

    Subclasses specify the DAO, model type, and exception classes; the
    lookup → ownership-check → delete logic is handled here.

    Class attributes:
        dao_cls: The DAO used for find/delete operations.
        not_found_error: Exception raised when one or more IDs are missing.
        delete_failed_error: Exception wrapped by the ``@transaction`` decorator.
        forbidden_error: Exception raised on ownership-check failure (optional).
        check_ownership: Whether to call ``raise_for_ownership`` per model.
    """

    dao_cls: type[Any]
    not_found_error: type[Exception]
    delete_failed_error: type[Exception]
    forbidden_error: type[Exception] | None = None
    check_ownership: bool = False

    def __init__(self, model_ids: list[int]) -> None:
        self._model_ids = model_ids
        self._models: list[Any] | None = None

    def run(self) -> None:
        from superset.utils.decorators import on_error, transaction  # noqa: E501

        @transaction(on_error=partial(on_error, reraise=self.delete_failed_error))
        def _execute(cmd: "BaseDeleteCommand") -> None:
            cmd.validate()
            assert cmd._models
            cmd.dao_cls.delete(cmd._models)

        _execute(self)

    def validate(self) -> None:
        self._models = self.dao_cls.find_by_ids(self._model_ids)
        if not self._models or len(self._models) != len(self._model_ids):
            raise self.not_found_error()

        if self.check_ownership:
            from superset import security_manager
            from superset.exceptions import SupersetSecurityException

            assert self.forbidden_error is not None
            for model in self._models:
                try:
                    security_manager.raise_for_ownership(model)
                except SupersetSecurityException as ex:
                    raise self.forbidden_error() from ex


class BaseFavoriteCommand(BaseCommand):
    """Generic add-favorite command.

    Subclasses provide ``dao_cls``, ``not_found_error``, ``access_denied_error``,
    ``fave_error``, and ``find_model`` / ``check_access`` if the default
    behaviour needs overriding.
    """

    dao_cls: type[Any]
    not_found_error: type[Exception]
    access_denied_error: type[Exception] | None = None
    fave_error: type[Exception]

    def __init__(self, resource_id: int | str) -> None:
        self._resource_id = resource_id
        self._model: Any | None = None

    def find_model(self) -> Any | None:
        return self.dao_cls.find_by_id(self._resource_id)

    def check_access(self, model: Any) -> None:
        """Override for resource-specific access checks."""

    def run(self) -> None:
        from superset.utils.decorators import on_error, transaction  # noqa: E501

        @transaction(on_error=partial(on_error, reraise=self.fave_error))
        def _execute(cmd: "BaseFavoriteCommand") -> None:
            cmd.validate()
            if cmd._model:
                cmd.dao_cls.add_favorite(cmd._model)

        _execute(self)

    def validate(self) -> None:
        model = self.find_model()
        if not model:
            raise self.not_found_error()
        self.check_access(model)
        self._model = model


class BaseUnfavoriteCommand(BaseCommand):
    """Generic remove-favorite command.

    Mirrors ``BaseFavoriteCommand`` but calls ``remove_favorite``.
    """

    dao_cls: type[Any]
    not_found_error: type[Exception]
    access_denied_error: type[Exception] | None = None
    unfave_error: type[Exception]

    def __init__(self, resource_id: int | str) -> None:
        self._resource_id = resource_id
        self._model: Any | None = None

    def find_model(self) -> Any | None:
        return self.dao_cls.find_by_id(self._resource_id)

    def check_access(self, model: Any) -> None:
        """Override for resource-specific access checks."""

    def run(self) -> None:
        from superset.utils.decorators import on_error, transaction  # noqa: E501

        @transaction(on_error=partial(on_error, reraise=self.unfave_error))
        def _execute(cmd: "BaseUnfavoriteCommand") -> None:
            cmd.validate()
            if cmd._model:
                cmd.dao_cls.remove_favorite(cmd._model)

        _execute(self)

    def validate(self) -> None:
        model = self.find_model()
        if not model:
            raise self.not_found_error()
        self.check_access(model)
        self._model = model


class CreateMixin:  # pylint: disable=too-few-public-methods
    @staticmethod
    def populate_owners(owner_ids: Optional[list[int]] = None) -> list[User]:
        """
        Populate list of owners, defaulting to the current user if `owner_ids` is
        undefined or empty. If current user is missing in `owner_ids`, current user
        is added unless belonging to the Admin role.

        :param owner_ids: list of owners by id's
        :raises OwnersNotFoundValidationError: if at least one owner can't be resolved
        :returns: Final list of owners
        """
        return populate_owner_list(owner_ids, default_to_user=True)


class UpdateMixin:
    @staticmethod
    def populate_owners(owner_ids: Optional[list[int]] = None) -> list[User]:
        """
        Populate list of owners. If current user is missing in `owner_ids`, current user
        is added unless belonging to the Admin role.

        :param owner_ids: list of owners by id's
        :raises OwnersNotFoundValidationError: if at least one owner can't be resolved
        :returns: Final list of owners
        """
        return populate_owner_list(owner_ids, default_to_user=False)

    @staticmethod
    def compute_owners(
        current_owners: Optional[list[User]],
        new_owners: Optional[list[int]],
    ) -> list[User]:
        """
        Handle list of owners for update events.

        :param current_owners: list of current owners
        :param new_owners: list of new owners specified in the update payload
        :returns: Final list of owners
        """
        return compute_owner_list(current_owners, new_owners)
