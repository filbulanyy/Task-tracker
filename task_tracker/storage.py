"""Сохранение и загрузка данных в JSON.

Модуль работает с интерфейсом Serializable, а не с конкретными классами (DIP).
"""
import json
import os
from task_tracker.exceptions import StorageError
from task_tracker.models.project import Project

def save_data(projects: list, filepath: str) -> None:
    """Сохранить список проектов в JSON-файл.

    Формат файла:
    {
        "projects": [
            {
                "id": "uuid",
                "name": "My Project",
                "members": [...],
                "tasks": [...]
            }
        ]
    }

    Требования:
    - Каждый проект/задача/пользователь сериализуется через to_dict()
    - При ошибке записи — StorageError
    - JSON с отступами (indent=2) для читаемости

    Args:
        projects: список объектов Project
        filepath: путь к файлу
    """
    try:
        projects_data = [project.to_dict() for project in projects]
        
        data = {"projects": projects_data}
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
    except (OSError, IOError, TypeError) as e:
        raise StorageError(f"Ошибка при сохранении данных в файл")


def load_data(filepath: str) -> list:
    """Загрузить список проектов из JSON-файла.

    Требования:
    - Если файл не существует — вернуть пустой список (не ошибка)
    - Для каждой задачи определить тип по полю "type" и вызвать from_dict()
    - При ошибке чтения/парсинга — StorageError

    Args:
        filepath: путь к файлу

    Returns:
        Список объектов Project
    """
    
    if not os.path.exists(filepath):
        return []
    
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        projects_data = data.get("projects", [])
        projects = []
        for project_data in projects_data:
            projects.append(Project.from_dict(project_data))
        return projects
        
    except json.JSONDecodeError as e:
        raise StorageError(f"Ошибка парсинга JSON в файле")
    except (OSError, IOError, KeyError, ValueError) as e:
        raise StorageError(f"Ошибка при загрузке данных из файла")
