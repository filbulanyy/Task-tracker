"""Миксины: TimestampMixin, HistoryMixin.

Миксины добавляют дополнительное поведение к классам через множественное наследование.
"""
from datetime import datetime
from typing import List, Dict, Any
from enum import Enum

class TimestampMixin:
    """Миксин: автоматическое обновление updated_at при изменении полей.

    Требования:
    - При любом изменении полей объекта обновлять self.updated_at = datetime.now()
    - Можно реализовать через переопределение __setattr__

    Подсказка:
        def __setattr__(self, name, value):
            super().__setattr__(name, value)
            if name != 'updated_at' and hasattr(self, 'updated_at'):
                super().__setattr__('updated_at', datetime.now())
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._updated_at = datetime.now()
        self._created_at = datetime.now()

    @property
    def updated_at(self):
        return self._updated_at
    
    @property
    def created_at(self):
        return self._created_at

    def __setattr__(self, name, value):
        super().__setattr__(name, value)
        if (name not in ('_updated_at', '_created_at', 'updated_at', 'created_at') 
                and hasattr(self, '_updated_at')):
            super().__setattr__('_updated_at', datetime.now())



class HistoryMixin:
    """Миксин: ведение истории изменений статуса.

    Атрибут:
        _history: list[dict] — список записей вида:
            {"from": "open", "to": "in_progress", "at": "2025-01-02T10:00:00"}

    Требования:
    - Инициализировать _history = [] (если отсутствует)
    - При каждом вызове change_status() добавлять запись в _history
    - Предоставить свойство history (read-only) для доступа к истории

    Подсказка: можно вызывать метод _record_transition(old, new) из change_status().
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._history: List[Dict[str, Any]] = []

    @property
    def history(self) -> List[Dict[str, Any]]:
        return self._history.copy()

    def _record_transition(self, old: Enum, new: Enum):
        old_value = old.value 
        new_value = new.value 
        
        self._history.append({
            "from": old_value,
            "to": new_value,
            "at": datetime.now().isoformat()
        })

