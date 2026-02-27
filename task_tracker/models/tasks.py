"""Конкретные типы задач: Bug, Feature, Epic."""
from task_tracker.enums import Priority, Status  
from task_tracker.models.base import Task
from task_tracker.validators import RangeValidator
from datetime import datetime


class Bug(Task):
    """Баг-репорт.

    Дополнительные поля:
        severity (int): критичность от 1 до 10 (через RangeValidator)
        steps_to_reproduce (str): шаги воспроизведения

    Оценка трудоёмкости: severity * 2 часов
    Метка: [BUG]
    """

    severity = RangeValidator(min_value=1, max_value=10)

    def __init__(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        severity: int = 1,
        steps_to_reproduce: str = "",
    ):
        super().__init__(title, description, priority)
        self.severity = severity
        self.steps_to_reproduce = steps_to_reproduce

    def estimate(self) -> float:
        """Оценка: severity * 2 часов."""
        return float(self.severity * 2)

    def label(self) -> str:
        """Метка: [BUG]"""
        return "[BUG]"
    
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "severity": self.severity,
            "steps_to_reproduce": self.steps_to_reproduce
        })
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> "Bug":
        """Создать Bug из словаря."""
        bug = cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", Priority.MEDIUM.value)),
            severity=data.get("severity", 1),      
            steps_to_reproduce=data.get("steps_to_reproduce", "")
        )
        bug.id = data["id"]
        bug._status = Status(data["status"])
        bug._created_at = datetime.fromisoformat(data["created_at"])
        bug._updated_at = datetime.fromisoformat(data["updated_at"])
        bug._history = data.get("history", [])
        return bug


class Feature(Task):
    """Запрос на новую функциональность.

    Дополнительные поля:
        business_value (int): бизнес-ценность от 1 до 10 (через RangeValidator)
        complexity (int): техническая сложность от 1 до 10 (через RangeValidator)

    Оценка трудоёмкости: (business_value + complexity) * 1.5 часов
    Метка: [FEATURE]
    """

    business_value = RangeValidator(min_value=1, max_value=10)
    complexity = RangeValidator(min_value=1, max_value=10)

    def __init__(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        business_value: int = 5,
        complexity: int = 5,
    ):
        super().__init__(title, description, priority)
        self.business_value = business_value
        self.complexity = complexity

    def estimate(self) -> float:
        """Оценка: (business_value + complexity) * 1.5 часов."""
        return float((self.business_value + self.complexity) * 1.5)

    def label(self) -> str:
        """Метка: [FEATURE]"""
        return "[FEATURE]"
    
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "business_value": self.business_value,
            "complexity": self.complexity
        })
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> "Feature":
        """Создать Feature из словаря."""
        feature = cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", Priority.MEDIUM.value)),
            business_value=data.get("business_value", 5), 
            complexity=data.get("complexity", 5)           
        )
        feature.id = data["id"]
        feature._status = Status(data["status"])
        feature._created_at = datetime.fromisoformat(data["created_at"])
        feature._updated_at = datetime.fromisoformat(data["updated_at"])
        feature._history = data.get("history", [])
        return feature

class Epic(Task):
    """Эпик — крупная задача, содержащая подзадачи.

    Дополнительные поля:
        subtasks (list[Task]): список подзадач (Bug или Feature)

    Оценка трудоёмкости: сумма estimate() всех подзадач × 1.2
    Метка: [EPIC]
    """

    def __init__(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        subtasks: list | None = None,
    ):
        super().__init__(title, description, priority)
        self.subtasks: list[Task] = subtasks if subtasks is not None else []

    def estimate(self) -> float:
        """Оценка: сумма estimate() подзадач × 1.2 (коэффициент координации)."""
        total = sum(task.estimate() for task in self.subtasks)
        return total * 1.2

    def label(self) -> str:
        """Метка: [EPIC]"""
        return "[EPIC]"
    
    def add_subtask(self, task: Task) -> None:
        self.subtasks.append(task)
        self._updated_at = datetime.now()
        
    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "subtasks": [task.to_dict() for task in self.subtasks]
        })
        return data
    
    @classmethod
    def from_dict(cls, data: dict):
        from task_tracker.models.tasks import Bug, Feature
        
        epic = cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data.get("priority", Priority.MEDIUM.value))
        )
        epic.id = data["id"]
        epic._status = Status(data["status"])
        epic._created_at = datetime.fromisoformat(data["created_at"])
        epic._updated_at = datetime.fromisoformat(data["updated_at"])
        epic._history = data.get("history", [])
        
        for subtask_data in data.get("subtasks", []):
            subtask_type = subtask_data["type"]
            if subtask_type == "bug":
                subtask = Bug.from_dict(subtask_data)
            elif subtask_type == "feature":
                subtask = Feature.from_dict(subtask_data)
            epic.subtasks.append(subtask)
        
        return epic