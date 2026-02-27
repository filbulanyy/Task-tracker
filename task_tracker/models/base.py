"""Абстрактный базовый класс задачи Task."""

import uuid
from abc import ABC, abstractmethod
from datetime import datetime

from task_tracker.enums import Priority, Status
from task_tracker.interfaces import Displayable, Serializable
from task_tracker.mixins import HistoryMixin, TimestampMixin
from task_tracker.exceptions import ValidationError
from task_tracker.validators import StringLengthValidator



class Task(Serializable, Displayable, TimestampMixin, HistoryMixin, ABC):
    """Абстрактный базовый класс задачи.

    Поля:
        id (str): уникальный идентификатор (UUID4)
        title (str): название задачи (3–128 символов, через property)
        description (str): описание задачи
        _status (Status): текущий статус (защищённое поле)
        priority (Priority): приоритет
        assignee (User | None): исполнитель
        created_at (datetime): дата создания
        updated_at (datetime): дата последнего изменения

    Абстрактные методы (реализуются в наследниках):
        estimate() -> float: оценка трудоёмкости в часах
        label() -> str: строковая метка типа ([BUG], [FEATURE], [EPIC])

    Магические методы (нужно реализовать):
        __str__: [LABEL] #id_short — title (PRIORITY)
        __repr__: ClassName(id='...', title='...', status=STATUS)
        __eq__, __hash__: сравнение и хеширование по id
        __lt__, __le__, __gt__, __ge__: сравнение по priority (для сортировки)

    Инкапсуляция:
        - status доступен только на чтение (через @property)
        - изменение статуса — только через change_status()
        - title валидируется через property setter (3–128 символов)
    """

    def __init__(
    self,
    title: str,
    description: str = "",
    priority: Priority = Priority.MEDIUM,
):
        super().__init__()
    
        self.id = str(uuid.uuid4())
        self.title = title
        self.description = description
        self._status = Status.OPEN
        self.priority = priority
        self.assignee = None

    # ── title property ──────────────────────────────────────────────

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        # TODO: Добавьте валидацию длины (3–128 символов).
        # При невалидном значении выбрасывайте ValidationError.
        if not isinstance(value, str):
            raise ValidationError("Название должно быть строкой")
        if len(value) < 3 or len(value) > 128:
            raise ValidationError("Название должно быть от 3 до 128 символов")
        self._title = value

    # ── status property ─────────────────────────────────────────────

    @property
    def status(self) -> Status:
        return self._status

    def change_status(self, new_status: Status) -> None:
        """Изменить статус задачи с проверкой допустимости перехода.

        Допустимые переходы определены в enums.VALID_TRANSITIONS.
        При недопустимом переходе — InvalidStatusTransitionError.
        При изменении — обновить updated_at и записать в историю (HistoryMixin).

        Args:
            new_status: новый статус
        """
        from task_tracker.enums import VALID_TRANSITIONS
        from task_tracker.exceptions import InvalidStatusTransitionError
    
        old_status = self._status
    
        if new_status not in VALID_TRANSITIONS[old_status]:
            raise InvalidStatusTransitionError(
                f"Нельзя перейти из {old_status.value} в {new_status.value}"
            )
    
        self._status = new_status
        
        self._record_transition(old_status, new_status)

    # ── абстрактные методы ──────────────────────────────────────────

    @abstractmethod
    def estimate(self) -> float:
        """Оценка трудоёмкости в часах. Зависит от типа задачи."""
        ...

    @abstractmethod
    def label(self) -> str:
        """Строковая метка типа задачи: [BUG], [FEATURE], [EPIC]."""
        ...

    # ── Serializable ────────────────────────────────────────────────

    def to_dict(self) -> dict:
        """Сериализовать задачу в словарь.

        Должен включать поле "type" ("bug", "feature", "epic"),
        assignee_id вместо объекта User, даты в ISO 8601.
        """
        return {
            "id": self.id,
            "type": self.__class__.__name__.lower(),
            "title": self.title,
            "description": self.description,
            "status": self._status.value,
            "priority": self.priority.value,
            "assignee_id": self.assignee.id if self.assignee else None,
            "created_at": self._created_at.isoformat(),
            "updated_at": self._updated_at.isoformat(),
            "history": self._history
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Создать задачу из словаря. Выбор класса по полю 'type'."""
        from task_tracker.models.tasks import Bug, Feature, Epic
        
        task_type = data.get("type", "").lower()
        
        if task_type == "bug":
            task_class = Bug
        elif task_type == "feature":
            task_class = Feature
        elif task_type == "epic":
            task_class = Epic
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")
        
        task = task_class(
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", Priority.MEDIUM.value))
        )
        
        task.id = data["id"]
        task._status = Status(data["status"])
        task._created_at = datetime.fromisoformat(data["created_at"])
        task._updated_at = datetime.fromisoformat(data["updated_at"])
        task._history = data.get("history", [])
        
        return task

    # ── Displayable ─────────────────────────────────────────────────

    def short_display(self) -> str:
        """Краткое представление: [LABEL] title — PRIORITY — STATUS"""
        priority_name = self.priority.name
        status_value = self._status.value
        return f"{self.label()} {self.title} — {priority_name} — {status_value}"

    def full_display(self) -> str:
        """Полное представление со всеми полями."""
        
        if self.assignee :
            assignee_name = self.assignee.name 
        else:
            "Не назначен"
            
        return f"""
{self.label()} {self.title}
ID: {self.id}
Статус: {self._status.value}
Приоритет: {self.priority.name}
Исполнитель: {assignee_name}
Создано: {self._created_at.strftime('%Y-%m-%d %H:%M:%S')}
Обновлено: {self._updated_at.strftime('%Y-%m-%d %H:%M:%S')}
Описание: {self.description}
Оценка: {self.estimate():.1f} ч.
"""


    # ── Магические методы (TODO: реализовать) ───────────────────────
    # __str__:  [BUG] #abc12 — Fix login (HIGH)
    # __repr__: Bug(id='abc12', title='Fix login', status=OPEN)
    # __eq__, __hash__: по id
    # __lt__, __le__, __gt__, __ge__: по priority.value
    
    def __str__(self) -> str:
        id_short = self.id[-6:]
        priority_name = self.priority.name
        return f"{self.label()} #{id_short} — {self.title} ({priority_name})"
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id='{self.id}', title='{self.title}', status={self._status})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Task):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
    
    def __lt__(self, other) -> bool:
        if not isinstance(other, Task):
            return NotImplemented
        return self.priority.value < other.priority.value

    def __le__(self, other) -> bool:
        if not isinstance(other, Task):
            return NotImplemented
        return self.priority.value <= other.priority.value

    def __gt__(self, other) -> bool:
        if not isinstance(other, Task):
            return NotImplemented
        return self.priority.value > other.priority.value

    def __ge__(self, other) -> bool:
        if not isinstance(other, Task):
            return NotImplemented
        return self.priority.value >= other.priority.value
        