import unittest

from main import (
    CardiacEmergency,
    ConsoleApp,
    Department,
    DepartmentStrategy,
    Doctor,
    EmergencyFactory,
    EmergencyManager,
    HospitalManager,
    MassCasualtyStrategy,
    SeverityStrategy,
    Status,
    TraumaEmergency,
)

class EmergencyFactoryTests(unittest.TestCase):
    def setUp(self):
        self.factory = EmergencyFactory()

    def test_creates_requested_type(self):
        emergency = self.factory.create("cardiac", 1, Department.ICU)
        self.assertIsInstance(emergency, CardiacEmergency)
        self.assertEqual(emergency.status, Status.PENDING)

    def test_type_name_ignores_case(self):
        emergency = self.factory.create("CARDIAC", 1, Department.ICU)
        self.assertIsInstance(emergency, CardiacEmergency)

    def test_unknown_type_raises(self):
        with self.assertRaises(ValueError):
            self.factory.create("unknown", 1, Department.ICU)

    def test_zero_patients_raises(self):
        with self.assertRaises(ValueError):
            self.factory.create("trauma", 1, Department.ICU, 0)

class StrategyTests(unittest.TestCase):
    def setUp(self):
        self.emergency = TraumaEmergency(1, Department.ICU, 3)

    def test_severity(self):
        self.assertEqual(SeverityStrategy().calculate(self.emergency), 40)

    def test_department(self):
        self.assertEqual(DepartmentStrategy().calculate(self.emergency), 55)

    def test_mass_casualty(self):
        self.assertEqual(MassCasualtyStrategy().calculate(self.emergency), 55)

class ObserverTests(unittest.TestCase):
    def test_staff_receive_status_message(self):
        emergency = TraumaEmergency(7, Department.ICU)
        emergency.status = Status.IN_PROGRESS
        for observer_class in (Doctor, HospitalManager):
            observer = observer_class("Test", output=lambda message: None)
            observer.update(emergency, Status.PENDING)
            self.assertIn("#7", observer.notifications[0])
            self.assertIn("Pending to In Progress", observer.notifications[0])

class EmergencyManagerTests(unittest.TestCase):
    def setUp(self):
        self.manager = EmergencyManager(EmergencyFactory(), SeverityStrategy())
        self.doctor = Doctor("Test", output=lambda message: None)
        self.manager.attach(self.doctor)

    def test_queue_orders_by_priority(self):
        low = self.manager.report("fracture", Department.GENERAL_WARD)
        high = self.manager.report("cardiac", Department.ICU)
        self.assertEqual(self.manager.queue(), [high, low])

    def test_equal_priority_keeps_arrival_order(self):
        first = self.manager.report("trauma", Department.ICU)
        second = self.manager.report("trauma", Department.ICU)
        self.assertEqual(self.manager.queue(), [first, second])

    def test_changing_strategy_reorders_queue(self):
        cardiac = self.manager.report("cardiac", Department.ICU)
        fracture = self.manager.report("fracture", Department.ICU, 10)
        self.manager.set_strategy(MassCasualtyStrategy())
        self.assertEqual(self.manager.queue(), [fracture, cardiac])

    def test_status_changes_notify_observer(self):
        emergency = self.manager.report("trauma", Department.ICU)
        self.manager.start(emergency.emergency_id)
        self.manager.resolve(emergency.emergency_id)
        self.assertEqual(emergency.status, Status.RESOLVED)
        self.assertEqual(len(self.doctor.notifications), 2)
        self.assertEqual(self.manager.queue(), [])

    def test_cannot_resolve_pending_emergency(self):
        emergency = self.manager.report("trauma", Department.ICU)
        with self.assertRaises(ValueError):
            self.manager.resolve(emergency.emergency_id)

    def test_unknown_id_raises(self):
        with self.assertRaises(ValueError):
            self.manager.start(99)

    def test_detached_observer_is_not_notified(self):
        self.manager.detach(self.doctor)
        emergency = self.manager.report("trauma", Department.ICU)
        self.manager.start(emergency.emergency_id)
        self.assertEqual(self.doctor.notifications, [])

class ConsoleAppTests(unittest.TestCase):
    def run_app(self, inputs):
        factory = EmergencyFactory()
        manager = EmergencyManager(factory, SeverityStrategy())
        answers = iter(inputs)
        output = []
        ConsoleApp(manager, factory, lambda prompt: next(answers), output.append).run()
        return manager, output

    def test_report_from_menu(self):
        manager, _ = self.run_app(["1", "1", "2", "1", "0"])
        self.assertEqual(len(manager.queue()), 1)

    def test_bad_input_shows_error(self):
        _, output = self.run_app(["3", "abc", "0"])
        self.assertTrue(any(line.startswith("Error:") for line in output))

if __name__ == "__main__":
    unittest.main(verbosity=2) # limit text length of results