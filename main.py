from abc import ABC, abstractmethod
from enum import Enum

# built by: clem 
# 12/23/2026

class Department(Enum): # dept list
    EMERGENCY_WARD = "Emergency Ward"
    ICU = "Intensive Care Unit"
    GENERAL_WARD = "General Ward"

class Status(Enum): # status list
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"

# parent class for all functions
class Emergency:
    title = "Emergency"
    severity = 1

    def __init__(self, emergency_id, department, patients=1):
        if patients < 1:
            raise ValueError("Patients must be at least 1") # only raise error if less than 1
        self.emergency_id = emergency_id
        self.department = department
        self.patients = patients
        self.status = Status.PENDING # gives pending
        self.priority = 0 # gives no priority

    def __str__(self):
        return (
            f"#{self.emergency_id} {self.title} | {self.department.value} | "
            f"patients: {self.patients} | priority: {self.priority} | "
            f"{self.status.value}"
        )

# children classes, each sets their own title and severity
class CardiacEmergency(Emergency):
    title = "Cardiac Arrest"
    severity = 5

class TraumaEmergency(Emergency):
    title = "Trauma"
    severity = 4

class RespiratoryEmergency(Emergency):
    title = "Breathing Difficulty"
    severity = 3

class FractureEmergency(Emergency):
    title = "Fracture"
    severity = 2

# factory pattern, builds directory to link types to classes
class EmergencyFactory:
    def __init__(self):
        self._types = {
            "cardiac": CardiacEmergency,
            "trauma": TraumaEmergency,
            "respiratory": RespiratoryEmergency,
            "fracture": FractureEmergency,
        }

    def available_types(self):
        return list(self._types)

    def create(self, kind, emergency_id, department, patients=1):
        emergency_class = self._types.get(kind.lower())
        if emergency_class is None:
            raise ValueError(f"Unknown emergency type: {kind}")
        return emergency_class(emergency_id, department, patients)

class PriorityStrategy(ABC):
    name = ""

    @abstractmethod
    def calculate(self, emergency): # no logic, takes from child class
        pass

class SeverityStrategy(PriorityStrategy):
    name = "Severity"

    def calculate(self, emergency):
        return emergency.severity * 10

class DepartmentStrategy(PriorityStrategy):
    name = "Severity and department"

    WEIGHTS = {
        Department.ICU: 15,
        Department.EMERGENCY_WARD: 10,
        Department.GENERAL_WARD: 0,
    }

    def calculate(self, emergency):
        return emergency.severity * 10 + self.WEIGHTS[emergency.department]

class MassCasualtyStrategy(PriorityStrategy):
    name = "Mass casualty"

    def calculate(self, emergency):
        return emergency.severity * 10 + emergency.patients * 5

# observer pattern, defines the call each observer will use
class Observer(ABC):
    @abstractmethod
    def update(self, emergency, old_status):
        pass

class StaffMember(Observer):
    role = "Staff"

    def __init__(self, name, output=print):
        self.name = name
        self.notifications = []
        self._output = output

    def update(self, emergency, old_status):
        message = (
            f"{self.role} {self.name}: emergency #{emergency.emergency_id} "
            f"changed from {old_status.value} to {emergency.status.value}"
        )
        self.notifications.append(message)
        self._output(message)

# the following two classes inherit from StaffMember, and only change the role
class Doctor(StaffMember):
    role = "Doctor"

class HospitalManager(StaffMember):
    role = "Manager"

class EmergencyManager:
    def __init__(self, factory, strategy):
        self._factory = factory
        self._strategy = strategy
        self._emergencies = {}
        self._observers = []
        self._next_id = 1

    @property
    def strategy(self): # current rule return
        return self._strategy

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def report(self, kind, department, patients=1):
        emergency = self._factory.create(kind, self._next_id, department, patients)
        emergency.priority = self._strategy.calculate(emergency)
        self._emergencies[emergency.emergency_id] = emergency
        self._next_id += 1
        return emergency

    def set_strategy(self, strategy):
        self._strategy = strategy
        for emergency in self._emergencies.values():
            emergency.priority = strategy.calculate(emergency)

    def queue(self):
        active = [
            emergency
            for emergency in self._emergencies.values()
            if emergency.status != Status.RESOLVED
        ]
        # returns unresolved emergencies, highest score first. if tie, then return lower ID first
        return sorted(active, key=lambda item: (-item.priority, item.emergency_id))

    def start(self, emergency_id): # pending -> in progress
        self._change_status(emergency_id, Status.PENDING, Status.IN_PROGRESS)

    def resolve(self, emergency_id): # in progress -> resolved
        self._change_status(emergency_id, Status.IN_PROGRESS, Status.RESOLVED)

    def _change_status(self, emergency_id, required, new_status):
        emergency = self._emergencies.get(emergency_id)
        if emergency is None:
            raise ValueError(f"No emergency with ID {emergency_id}")
        if emergency.status != required:
            raise ValueError(
                f"Emergency #{emergency_id} is {emergency.status.value}. "
                f"It must be {required.value} first."
            )
        emergency.status = new_status
        self._notify(emergency, required)

    def _notify(self, emergency, old_status): # calls update()
        for observer in self._observers:
            observer.update(emergency, old_status)

class ConsoleApp:
    MENU = (
        "\n1. Report emergency\n"
        "2. Show queue\n"
        "3. Start treatment\n"
        "4. Resolve emergency\n"
        "5. Change priority rule\n"
        "0. Exit"
    )

    def __init__(self, manager, factory, read=input, write=print):
        self._manager = manager
        self._factory = factory
        self._read = read
        self._write = write
        self._strategies = [
            SeverityStrategy(),
            DepartmentStrategy(),
            MassCasualtyStrategy(),
        ]

    def run(self):
        actions = {
            "1": self._report,
            "2": self._show_queue,
            "3": self._start,
            "4": self._resolve,
            "5": self._change_strategy,
        }
        while True:
            self._write(self.MENU)
            choice = self._read("Choose: ").strip()
            if choice == "0":
                break
            action = actions.get(choice)
            if action is None:
                self._write("Invalid choice")
                continue
            try:
                action()
            except ValueError as error:
                self._write(f"Error: {error}")

    def _choose(self, label, options):  # prints numbered options and returns position of choice
        for number, option in enumerate(options, start=1):
            self._write(f"  {number}. {option}")
        number = int(self._read(f"{label}: "))
        if not 1 <= number <= len(options):
            raise ValueError("Choice out of range")
        return number - 1

    def _report(self): # asks type, dept, and patient count; reports case
        kinds = self._factory.available_types()
        kind = kinds[self._choose("Type", kinds)]
        departments = list(Department)
        names = [department.value for department in departments]
        department = departments[self._choose("Department", names)]
        patients = int(self._read("Number of patients: "))
        emergency = self._manager.report(kind, department, patients)
        self._write(f"Reported: {emergency}")

    def _show_queue(self): # prints rule and queue
        self._write(f"Priority rule: {self._manager.strategy.name}")
        queue = self._manager.queue()
        if not queue:
            self._write("The queue is empty")
        for emergency in queue:
            self._write(str(emergency))

    def _start(self): # asks for ID and starts treatment
        self._manager.start(int(self._read("Emergency ID: ")))

    def _resolve(self): # asks for ID to resolve case
        self._manager.resolve(int(self._read("Emergency ID: ")))

    def _change_strategy(self): # rule change, apply change
        names = [strategy.name for strategy in self._strategies]
        index = self._choose("Rule", names)
        self._manager.set_strategy(self._strategies[index])
        self._write(f"Priority rule set to {names[index]}")

def main():
    factory = EmergencyFactory()
    manager = EmergencyManager(factory, DepartmentStrategy())
    manager.attach(Doctor("Sara")) # sample data
    manager.attach(HospitalManager("Omar")) # sample data
    ConsoleApp(manager, factory).run()

if __name__ == "__main__":
    main()