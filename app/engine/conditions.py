from abc import ABC, abstractmethod


class Condition(ABC):

    @abstractmethod
    def evaluate(self, value, parameters):
        pass

class RecordsGreaterThan(Condition):

    def evaluate(self, value, parameters):

        records = parameters.get("records", 0)

        return records > value


class ExternalDomain(Condition):

    COMPANY_DOMAIN = "@company.com"

    def evaluate(self, value, parameters):

        email = parameters.get("to", "")

        is_external = not email.endswith(self.COMPANY_DOMAIN)

        return is_external == value


class PathContains(Condition):

    def evaluate(self, value, parameters):

        path = parameters.get("path", "")

        return value.lower() in path.lower()

CONDITIONS = {
    "records_gt": RecordsGreaterThan(),
    "external_domain": ExternalDomain(),
    "path_contains": PathContains(),
}