from abc import ABC, abstractmethod
from enum import Enum

class Department(Enum):
    pass

class Status(Enum):
    pass

class Emergency:
    def __init__(self, emergency_id, department, patients=1):
        pass

    def __str__(self):
        pass

class CardiacEmergency(Emergency):
    pass

class TraumaEmergency(Emergency):
    pass

class RespiratoryEmergency(Emergency):
    pass

class FractureEmergency(Emergency):
    pass

class EmergencyFactory:
    def __init__(self):
        pass

    def available_types(self):
        pass

    def create(self, kind, emergency_id, department, patients=1):
        pass

class PriorityStrategy(ABC):
    @abstractmethod
    def calculate(self, emergency):
        pass

class SeverityStrategy(PriorityStrategy):
    def calculate(self, emergency):
        pass

class DepartmentStrategy(PriorityStrategy):
    def calculate(self, emergency):
        pass

class MassCasualtyStrategy(PriorityStrategy):
    def calculate(self, emergency):
        pass

class Observer(ABC):
    @abstractmethod
    def update(self, emergency, old_status):
        pass

class StaffMember(Observer):
    def __init__(self, name, output=print):
        pass

    def update(self, emergency, old_status):
        pass

class Doctor(StaffMember):
    pass

class HospitalManager(StaffMember):
    pass

class EmergencyManager:
    def __init__(self, factory, strategy):
        pass

    @property
    def strategy(self):
        pass

    def attach(self, observer):
        pass

    def detach(self, observer):
        pass

    def report(self, kind, department, patients=1):
        pass

    def set_strategy(self, strategy):
        pass

    def queue(self):
        pass

    def start(self, emergency_id):
        pass

    def resolve(self, emergency_id):
        pass

    def _change_status(self, emergency_id, required, new_status):
        pass

    def _notify(self, emergency, old_status):
        pass

class ConsoleApp:
    def __init__(self, manager, factory, read=input, write=print):
        pass

    def run(self):
        pass

    def _choose(self, label, options):
        pass

    def _report(self):
        pass

    def _show_queue(self):
        pass

    def _start(self):
        pass

    def _resolve(self):
        pass

    def _change_strategy(self):
        pass

def main():
    pass

if __name__ == "__main__":
    main()