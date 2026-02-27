"""Логика интерактивного меню.

Модуль отвечает за взаимодействие с пользователем через консоль:
главное меню, подменю, ввод данных, вывод отчётов.
"""
from task_tracker.storage import load_data, save_data
from task_tracker.models.project import Project
from task_tracker.models.tasks import Bug, Feature, Epic
from task_tracker.models.user import User
from task_tracker.enums import Priority, Status, Role
from task_tracker.exceptions import ValidationError, InvalidStatusTransitionError


def run_cli(data_file: str = "data.json") -> None:
    """Запустить интерактивное меню."""
    try:
        projects = load_data(data_file)
        print(f"Загружено проектов: {len(projects)}")
    except Exception:
        projects = []
    
    current_project = None  
    
    while True:
        print("\n=== Task Tracker ===")
        if current_project:
            print(f"Текущий проект: {current_project.name} 📁")
        print("1. Управление проектами")
        print("2. Управление пользователями")
        print("3. Управление задачами")
        print("4. Отчёты")
        print("5. Сохранить и выйти")
        
        choice = input("Выберите действие: ").strip()
        
        if choice == "1":
            current_project = manage_projects_menu(projects, current_project)
        
        elif choice == "2":
            if current_project is None:
                print("Сначала выберите проект")
                input("Нажмите Enter...")
                continue
            manage_users_menu(current_project)
        
        elif choice == "3":
            if current_project is None:
                print("Сначала выберите проект")
                input("Нажмите Enter...")
                continue
            manage_tasks_menu(current_project)
        
        elif choice == "4":
            if current_project is None:
                print("Сначала выберите проект")
                input("Нажмите Enter...")
                continue
            reports_menu(current_project)
        
        elif choice == "5":
            try:
                save_data(projects, data_file)
                print(f"Данные сохранены в {data_file}")
                print("До свидания!")
                break
            except Exception as e:
                print(f"Ошибка сохранения: {e}")
                retry = input("Повторить попытку? (да/нет): ").strip().lower()
                if retry != "да":
                    print("Выход без сохранения")
                    break
        
        else:
            print("Неверный выбор, попробуйте снова")


def manage_projects_menu(projects, current_project):
    """Меню управления проектами."""
    while True:
        print("\n--- Управление проектами ---")
        print("Список проектов:")
        if not projects:
            print("  (нет проектов)")
        else:
            for i, p in enumerate(projects, 1):
                sign = "<--" if p == current_project else "  "
                print(f"  {i}. {sign}{p.name}")
        
        print("\n1. Создать проект")
        print("2. Выбрать проект")
        print("3. Назад")
        
        subchoice = input("Выберите действие: ").strip()
        
        if subchoice == "1":
            name = input("Название проекта: ").strip()
            if name:
                try:
                    new_project = Project(name)
                    projects.append(new_project)
                    print(f"Проект '{name}' создан")
                except ValidationError as e:
                    print(f"Ошибка: {e}")
            else:
                print("Название не может не содержать символов")
        
        elif subchoice == "2":
            if not projects:
                print("Нет проектов для выбора")
                continue
            
            try:
                idx = int(input("Номер проекта: ")) - 1
                if 0 <= idx < len(projects):
                    current_project = projects[idx]
                    print(f"Выбран проект: {current_project.name}")
                else:
                    print("Неверный номер")
            except ValueError:
                print("Введите число")
        
        elif subchoice == "3":
            return current_project
        else:
            print("Неверный выбор")

def manage_users_menu(project):
    """Меню управления пользователями."""
    while True:
        print(f"\n--- Пользователи проекта '{project.name}' ---")
        if not project.members:
            print("(нет пользователей)")
        else:
            for i, m in enumerate(project.members, 1):
                print(f"  {i}. {m.name} ({m.role.value})")
        
        print("\n1. Добавить пользователя")
        print("2. Удалить пользователя")
        print("3. Назад")
        
        subchoice = input("Выберите действие: ").strip()
        
        if subchoice == "1":
            add_user(project)
        elif subchoice == "2":
            remove_user(project)
        elif subchoice == "3":
            break
        else:
            print("Неверный выбор")


def add_user(project):
    """Добавить пользователя в проект."""
    name = input("Имя пользователя: ").strip()
    if not name:
        print("Имя не может быть не содержать символов")
        return
    
    print("\nВыберите роль:")
    roles = list(Role)
    for i, r in enumerate(roles, 1):
        print(f"  {i}. {r.value}")
    
    try:
        role_idx = int(input("Номер роли: ")) - 1
        if 0 <= role_idx < len(roles):
            user = User(name, roles[role_idx])
            project.members.append(user)
            print(f"Пользователь {name} ({roles[role_idx].value}) добавлен")
        else:
            print("Неверный номер роли")
    except ValueError:
        print("Введите число")
    except ValidationError as e:
        print(f"Ошибка: {e}")


def remove_user(project):
    """Удалить пользователя из проекта."""
    if not project.members:
        print("Нет пользователей для удаления")
        return
    
    print("\nВыберите пользователя для удаления:")
    for i, m in enumerate(project.members, 1):
        print(f"  {i}. {m.name} ({m.role.value})")
    
    try:
        idx = int(input("Номер пользователя: ")) - 1
        if 0 <= idx < len(project.members):
            user = project.members[idx]
            confirm = input(f"Удалить пользователя '{user.name}'? (да/нет): ").strip().lower()
            if confirm == "да":
                assigned_tasks = [t for t in project.tasks if t.assignee == user]
                if assigned_tasks:
                    print(f"Пользователь назначен на {len(assigned_tasks)} задач(и)")
                    reassign = input("Всё равно удалить? (да/нет): ").strip().lower()
                    if reassign != "да":
                        print("Удаление отменено")
                        return
                
                project.members.pop(idx)
                for task in assigned_tasks:
                    task.assignee = None
                print(f"Пользователь {user.name} удалён")
            else:
                print("Удаление отменено")
        else:
            print("Неверный номер")
    except ValueError:
        print("Введите число")


def manage_tasks_menu(project):
    """Меню управления задачами."""
    while True:
        print(f"\n=== Задачи проекта '{project.name}' ===")
        print("1. Создать задачу")
        print("2. Список задач (с фильтрами)")
        print("3. Изменить статус задачи")
        print("4. Назначить исполнителя")
        print("5. Показать детали задачи")
        print("6. Удалить задачу")
        print("7. Назад")
        
        choice = input("Выберите действие: ").strip()
        
        if choice == "1":
            create_task(project)
        elif choice == "2":
            list_tasks_with_filters(project)
        elif choice == "3":
            change_task_status(project)
        elif choice == "4":
            assign_task(project)
        elif choice == "5":
            show_task_details(project)
        elif choice == "6":
            delete_task(project)
        elif choice == "7":
            break
        else:
            print("Неверный выбор")


def create_task(project):
    """Создать новую задачу."""
    print("\n--- Создание задачи ---")
    print("Тип задачи:")
    print("  1. Bug")
    print("  2. Feature")
    print("  3. Epic")
    
    t = input("Выберите тип (1-3): ").strip()
    title = input("Название: ").strip()
    
    if not title:
        print("Название обязательно")
        return
    
    if len(title) < 3:
        print("Название должно быть не короче 3 символов")
        return
    
    if len(title) > 128:
        print("Название должно быть не длиннее 128 символов")
        return
    
    description = input("Описание (Enter - пропустить): ").strip()
    
    print("\nПриоритет:")
    priorities = list(Priority)
    for i, p in enumerate(priorities, 1):
        print(f"  {i}. {p.name}")
    
    try:
        p_idx = int(input("Выберите приоритет (1-4): ")) - 1
        if not (0 <= p_idx < len(priorities)):
            print("Неверный приоритет")
            return
        priority = priorities[p_idx]
        
        if t == "1": 
            try:
                severity = int(input("Критичность (1-10): "))
                if severity < 1 or severity > 10:
                    print("Критичность должна быть от 1 до 10")
                    return
            except ValueError:
                print("Введите число")
                return
            task = Bug(title, description, priority, severity)
        
        elif t == "2":  
            try:
                business_value = int(input("Бизнес-ценность (1-10): "))
                complexity = int(input("Сложность (1-10): "))
                if business_value < 1 or business_value > 10:
                    print("Бизнес-ценность должна быть от 1 до 10")
                    return
                if complexity < 1 or complexity > 10:
                    print("Сложность должна быть от 1 до 10")
                    return
            except ValueError:
                print("Введите число")
                return
            task = Feature(title, description, priority, business_value, complexity)
        
        elif t == "3":  
            task = Epic(title, description, priority)
        
        else:
            print("Неверный тип задачи")
            return
        
        project.tasks.append(task)
        print(f"Задача '{title}' создана")
    
    except ValidationError as e:
        print(f"Ошибка валидации: {e}")


def list_tasks_with_filters(project):
    """Список задач с фильтрами."""
    if not project.tasks:
        print("Нет задач")
        input("Нажмите Enter...")
        return
    
    print("\n--- Фильтры (Enter - пропустить) ---")
    status_filter = input("Статус (open/in_progress/in_review/done/closed): ").strip().lower()
    priority_filter = input("Приоритет (low/medium/high/critical): ").strip().lower()
    type_filter = input("Тип (bug/feature/epic): ").strip().lower()
    assignee_filter = input("Исполнитель (имя): ").strip().lower()
    
    tasks = project.tasks.copy()
    
    if status_filter:
        try:
            status = Status(status_filter)
            tasks = [t for t in tasks if t.status == status]
        except ValueError:
            print(f"Неверный статус: {status_filter}")
    
    if priority_filter:
        try:
            priority_map = {"low": Priority.LOW, "medium": Priority.MEDIUM, 
                           "high": Priority.HIGH, "critical": Priority.CRITICAL}
            if priority_filter in priority_map:
                priority = priority_map[priority_filter]
                tasks = [t for t in tasks if t.priority == priority]
            else:
                print(f"Неверный приоритет: {priority_filter}")
        except:
            pass
    
    if type_filter:
        if type_filter == "bug":
            tasks = [t for t in tasks if isinstance(t, Bug)]
        elif type_filter == "feature":
            tasks = [t for t in tasks if isinstance(t, Feature)]
        elif type_filter == "epic":
            tasks = [t for t in tasks if isinstance(t, Epic)]
        else:
            print(f"Неверный тип: {type_filter}")
    
    if assignee_filter:
        tasks = [t for t in tasks if t.assignee and assignee_filter in t.assignee.name.lower()]
    
    print("\nСортировка:")
    print("  1. По приоритету")
    print("  2. По дате создания")
    print("  3. По оценке")
    sort_choice = input("Выберите тип сортировки (Enter - по приоритету): ").strip()
    
    if sort_choice == "2":
        tasks.sort(key=lambda t: t.created_at)
    elif sort_choice == "3":
        tasks.sort(key=lambda t: t.estimate())
    else:
        tasks.sort(key=lambda t: t.priority.value, reverse=True)
    
    print(f"\n--- Задачи (найдено: {len(tasks)}) ---")
    if not tasks:
        print("  Нет задач, соответствующих фильтрам")
    else:
        for i, task in enumerate(tasks, 1):
            assignee = task.assignee.name if task.assignee else "не назначен"
            if task.description:
                print(f"  {i}. {task.short_display()} | {task.description} | Исполнитель: {assignee}")
            else:
                print(f"  {i}. {task.short_display()} | Исполнитель: {assignee}")
    input("\nНажмите Enter для продолжения...")


def change_task_status(project):
    """Изменить статус задачи."""
    if not project.tasks:
        print("Нет задач")
        return
    
    print("\n--- Выберите задачу ---")
    for i, task in enumerate(project.tasks, 1):
        if task.description:
            print(f"  {i}. {task.short_display()} | {task.description}")
        else:
            print(f"  {i}. {task.short_display()}")
    try:
        idx = int(input("Номер задачи: ")) - 1
        if not (0 <= idx < len(project.tasks)):
            print("Неверный номер задачи")
            return
        
        task = project.tasks[idx]
        
        print(f"\nТекущий статус: {task.status.value}")
        print("\nДоступные статусы:")
        statuses = list(Status)
        for i, s in enumerate(statuses, 1):
            print(f"  {i}. {s.value}")
        
        s_idx = int(input("Выберите новый статус: ")) - 1
        if not (0 <= s_idx < len(statuses)):
            print("Неверный номер статуса")
            return
        
        new_status = statuses[s_idx]
        task.change_status(new_status)
        print(f"Статус задачи изменён на {new_status.value}")
    
    except ValueError:
        print("Введите число")
    except InvalidStatusTransitionError as e:
        print(f"Ошибка: {e}")
    except Exception as e:
        print(f"Ошибка: {e}")


def assign_task(project):
    """Назначить исполнителя задачи."""
    if not project.tasks:
        print("Нет задач")
        return
    
    if not project.members:
        print("Нет участников в проекте")
        return
    
    print("\n--- Выберите задачу ---")
    for i, task in enumerate(project.tasks, 1):
        current = f" (текущий: {task.assignee.name})" if task.assignee else ""
        print(f"  {i}. {task.short_display()}{current}")
    
    try:
        t_idx = int(input("Номер задачи: ")) - 1
        if not (0 <= t_idx < len(project.tasks)):
            print("Неверный номер задачи")
            return
        
        task = project.tasks[t_idx]
        
        print("\n--- Выберите исполнителя ---")
        for i, user in enumerate(project.members, 1):
            print(f"  {i}. {user.name} ({user.role.value})")
        
        u_idx = int(input("Номер исполнителя: ")) - 1
        if not (0 <= u_idx < len(project.members)):
            print("Неверный номер исполнителя")
            return
        
        task.assignee = project.members[u_idx]
        print(f"Исполнитель назначен: {task.assignee.name}")
    
    except ValueError:
        print("Введите число")


def show_task_details(project):
    """Показать детали задачи."""
    if not project.tasks:
        print("Нет задач")
        return
    
    print("\n--- Выберите задачу ---")
    for i, task in enumerate(project.tasks, 1):
        print(f"  {i}. {task.short_display()}")
    
    try:
        idx = int(input("Номер задачи: ")) - 1
        if not (0 <= idx < len(project.tasks)):
            print("Неверный номер задачи")
            return
        
        task = project.tasks[idx]
        print(task.full_display())
        
        if task.description:
            print(f"\n Описание:\n{task.description}")
        
        if hasattr(task, 'history') and task.history:
            print("\nИстория изменений статуса:")
            for record in task.history[-5:]: 
                print(f"  {record['from']} → {record['to']} ({record['at'][:16]})")
        
        input("\nНажмите Enter для продолжения...")
    
    except ValueError:
        print("Введите число")


def delete_task(project):
    """Удалить задачу."""
    if not project.tasks:
        print("Нет задач")
        return
    
    print("\n--- Выберите задачу для удаления ---")
    for i, task in enumerate(project.tasks, 1):
        print(f"  {i}. {task.short_display()}")
    
    try:
        idx = int(input("Номер задачи: ")) - 1
        if not (0 <= idx < len(project.tasks)):
            print("Неверный номер задачи")
            return
        
        task = project.tasks[idx]
        
        is_subtask = False
        for t in project.tasks:
            if isinstance(t, Epic) and task in t.subtasks:
                is_subtask = True
                break
        
        if is_subtask:
            print("Эта задача является подзадачей в эпике")
            confirm = input("Всё равно удалить? (да/нет): ").strip().lower()
            if confirm != "да":
                print("Удаление отменено")
                return
        
        confirm = input(f"Удалить задачу '{task.title}'? (да/нет): ").strip().lower()
        if confirm == "да":
            project.tasks.pop(idx)
            print("Задача удалена")
        else:
            print("Удаление отменено")
    
    except ValueError:
        print("Введите число")
        

def reports_menu(project):
    """Меню отчётов."""
    while True:
        print(f"\n=== Отчёты по проекту '{project.name}' ===")
        print("1. Сводка по проекту")
        print("2. Задачи по исполнителям")
        print("3. Оценка трудоёмкости")
        print("4. Назад")
        
        choice = input("Выберите действие: ").strip()
        
        if choice == "1":
            project_summary(project)
        elif choice == "2":
            tasks_by_assignee(project)
        elif choice == "3":
            estimate_summary(project)
        elif choice == "4":
            break
        else:
            print("Неверный выбор")


def project_summary(project):
    """Сводка по проекту."""
    print(f"СВОДКА ПО ПРОЕКТУ: {project.name}")
    print(f"Всего задач: {len(project.tasks)}")
    
    if not project.tasks:
        print("\n  В проекте нет задач")
        input("\nНажмите Enter...")
        return
    
    status_counts = {}
    for task in project.tasks:
        status_counts[task.status] = status_counts.get(task.status, 0) + 1
    
    print("\n По статусам:")
    for status in Status:
        count = status_counts.get(status, 0)
        print(f"  {status.value} ({count})")
    
    type_counts = {"Bug": 0, "Feature": 0, "Epic": 0}
    for task in project.tasks:
        type_counts[task.__class__.__name__] += 1
    
    print("\nПо типам:")
    for task_type, count in type_counts.items():
        if count > 0:
            print(f"  {task_type:7}: {count}")
    
    priority_counts = {}
    for task in project.tasks:
        priority_counts[task.priority] = priority_counts.get(task.priority, 0) + 1
    
    print("\nПо приоритетам:")
    for priority in Priority:
        count = priority_counts.get(priority, 0)
        print(f"  {priority.name:8}: {count}")
    
    input("\nНажмите Enter для продолжения...")


def tasks_by_assignee(project):
    """Отчёт по задачам, сгруппированным по исполнителям."""
    print(f"ЗАДАЧИ ПО ИСПОЛНИТЕЛЯМ: {project.name}")
    
    if not project.tasks:
        print("\n  В проекте нет задач")
        input("\nНажмите Enter...")
        return
    
    by_assignee = {}
    unassigned = []
    
    for task in project.tasks:
        if task.assignee:
            by_assignee.setdefault(task.assignee, []).append(task)
        else:
            unassigned.append(task)
    
    if by_assignee:
        print("\nНазначенные задачи:")
        for assignee, tasks in by_assignee.items():
            print(f"\n  {assignee.name} ({assignee.role.value}):")
            for task in tasks:  
                print(f" {task.short_display()}")
    
    if unassigned:
        print("\n Неназначенные задачи:")
        for task in unassigned:
            print(f" {task.short_display()}")
    
    input("\nНажмите Enter для продолжения...")


def estimate_summary(project):
    """Отчёт по оценке трудоёмкости."""
    print(f"ОЦЕНКА ТРУДОЁМКОСТИ: {project.name}")
    
    if not project.tasks:
        print("\n  В проекте нет задач")
        input("\nНажмите Enter...")
        return
    
    total = 0
    by_type = {"Bug": 0.0, "Feature": 0.0, "Epic": 0.0}
    task_estimates = []
    
    for task in project.tasks:
        est = task.estimate()
        total += est
        task_type = task.__class__.__name__
        by_type[task_type] = by_type.get(task_type, 0.0) + est
        task_estimates.append((task, est))
    
    print(f"\n Общая оценка: {total:.1f} часов")
    
    print("\n По типам:")
    for task_type, hours in by_type.items():
        if hours > 0:
            print(f"  {task_type}: {hours} ч ")
    
    task_estimates.sort(key=lambda x: x[1], reverse=True)
    print("\n Топ-5 самых трудоёмких задач:")
    for i, (task, hours) in enumerate(task_estimates[:5], 1):
        print(f"  {i}. {task.short_display()} - {hours} ч")
    
    input("\nНажмите Enter для продолжения...")