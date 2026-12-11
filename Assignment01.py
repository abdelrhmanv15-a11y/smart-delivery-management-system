from copy import copy
from decimal import Decimal, InvalidOperation


def _required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} cannot be empty.")
    return value.strip()


def _decimal_value(value, field, *, allow_zero=False):
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{field} must be a number.") from None

    if not number.is_finite():
        raise ValueError(f"{field} must be a finite number.")
    if number < 0 or (number == 0 and not allow_zero):
        minimum = "at least 0" if allow_zero else "greater than 0"
        raise ValueError(f"{field} must be {minimum}.")
    return number


# Classes
class DeliveryAddress:
    def __init__(self, city, street, building_number):
        self.City = city
        self.Street = street
        self.BuildingNumber = building_number

    @property
    def City(self):
        return self._city

    @City.setter
    def City(self, value):
        self._city = _required_text(value, "City")

    @property
    def Street(self):
        return self._street

    @Street.setter
    def Street(self, value):
        self._street = _required_text(value, "Street")

    @property
    def BuildingNumber(self):
        return self._building_number

    @BuildingNumber.setter
    def BuildingNumber(self, value):
        if type(value) is not int:
            raise ValueError("Building number must be an integer.")
        self._building_number = value

    def GetFullAddress(self):
        return f"{self.BuildingNumber} {self.Street}, {self.City}"


class Shipment:
    _title = "Shipment"

    def __init__(self, tracking_code, description, weight, delivery_fee, destination):
        self.__tracking_code = _required_text(tracking_code, "Tracking code")
        self.Description = description
        self.Weight = weight
        self.__delivery_fee = _decimal_value(delivery_fee, "Delivery fee")
        self.Destination = destination

    @property
    def TrackingCode(self):
        return self.__tracking_code

    @property
    def Description(self):
        return self.__description

    @Description.setter
    def Description(self, value):
        self.__description = _required_text(value, "Description")

    @property
    def Weight(self):
        return self.__weight

    @Weight.setter
    def Weight(self, value):
        self.__weight = _decimal_value(value, "Weight")

    @property
    def DeliveryFee(self):
        return self.__delivery_fee

    @property
    def Destination(self):
        return self._destination

    @Destination.setter
    def Destination(self, value):
        if not isinstance(value, DeliveryAddress):
            raise ValueError("Destination must be a delivery address.")
        self._destination = value

    @property
    def EstimatedCost(self):
        return self.DeliveryFee + self.Weight * 5

    def UpdateDeliveryFee(self, new_fee):
        try:
            self.__delivery_fee = _decimal_value(new_fee, "Delivery fee")
        except ValueError:
            return

    def _details(self):
        return [
            f"Tracking Code: {self.TrackingCode}",
            f"Description: {self.Description}",
            f"Weight: {self.Weight:f} KG",
            f"Delivery Fee: {self.DeliveryFee:f} EGP",
            f"Destination: {self.Destination.GetFullAddress()}",
        ]

    def PrintShipment(self):
        print(self._title)
        for line in self._details():
            print(line)
        print(f"Estimated Cost: {self.EstimatedCost:f} EGP")


class StandardShipment(Shipment):
    _title = "Standard Shipment"


class ExpressShipment(Shipment):
    _title = "Express Shipment"

    def __init__(self, tracking_code, description, weight, delivery_fee, destination, extra_fee):
        super().__init__(tracking_code, description, weight, delivery_fee, destination)
        self.ExtraFee = extra_fee

    @property
    def ExtraFee(self):
        return self._extra_fee

    @ExtraFee.setter
    def ExtraFee(self, value):
        self._extra_fee = _decimal_value(value, "Extra fee", allow_zero=True)

    @property
    def EstimatedCost(self):
        return super().EstimatedCost + self.ExtraFee

    def _details(self):
        return super()._details() + [f"Extra Fee: {self.ExtraFee:f} EGP"]


class InternationalShipment(Shipment):
    _title = "International Shipment"

    def __init__(self, tracking_code, description, weight, delivery_fee, destination,
                 destination_country, customs_fee):
        super().__init__(tracking_code, description, weight, delivery_fee, destination)
        self.DestinationCountry = destination_country
        self.CustomsFee = customs_fee

    @property
    def DestinationCountry(self):
        return self._destination_country

    @DestinationCountry.setter
    def DestinationCountry(self, value):
        self._destination_country = _required_text(value, "Destination country")

    @property
    def CustomsFee(self):
        return self._customs_fee

    @CustomsFee.setter
    def CustomsFee(self, value):
        self._customs_fee = _decimal_value(value, "Customs fee", allow_zero=True)

    @property
    def EstimatedCost(self):
        return super().EstimatedCost + self.CustomsFee

    def _details(self):
        return super()._details() + [
            f"Destination Country: {self.DestinationCountry}",
            f"Customs Fee: {self.CustomsFee:f} EGP",
        ]


class DeliveryCenter:
    def __init__(self, center_name):
        self.CenterName = _required_text(center_name, "Delivery center name")
        self.__shipments = [None] * 20

    def _position_of(self, tracking_code):
        for position, shipment in enumerate(self.__shipments):
            if shipment is not None and shipment.TrackingCode == tracking_code:
                return position
        return None

    def indexer(self, index, replacement=None):
        """Get by position or tracking code, or replace a shipment by position."""
        if isinstance(index, str) and replacement is None:
            index = self._position_of(index)
        if type(index) is not int or not 0 <= index < len(self.__shipments):
            return None
        if replacement is not None:
            if not isinstance(replacement, Shipment):
                raise TypeError("Replacement must be a shipment.")
            self.__shipments[index] = replacement
            return None
        return self.__shipments[index]

    def AddShipment(self, shipment):
        if not isinstance(shipment, Shipment):
            return False
        for position, current_shipment in enumerate(self.__shipments):
            if current_shipment is None:
                self.indexer(position, shipment)
                return True
        return False

    def RemoveShipment(self, tracking_code):
        position = self._position_of(tracking_code)
        if position is None:
            return False
        self.__shipments[position] = None
        return True

    def PrintAllShipments(self):
        print(f"\nDelivery Center: {self.CenterName}")
        for position in range(len(self.__shipments)):
            shipment = self.indexer(position)
            if shipment is not None:
                print("-" * 40)
                shipment.PrintShipment()


def _read_input(label, convert):
    while True:
        value = input(f"{label}: ")
        try:
            return convert(value)
        except ValueError as error:
            print(error)


def _read_text(label):
    return _read_input(label, lambda value: _required_text(value, label))


def _read_decimal(label, *, allow_zero=False):
    return _read_input(label, lambda value: _decimal_value(value, label, allow_zero=allow_zero))


def _read_shipment(shipment_type):
    print(f"\nEnter {shipment_type._title} Data")
    tracking_code = _read_text("Tracking Code")
    description = _read_text("Description")
    weight = _read_decimal("Weight (KG)")
    delivery_fee = _read_decimal("Delivery Fee (EGP)")
    city = _read_text("City")
    street = _read_text("Street")
    building_number = _read_input("Building Number", int)
    destination = DeliveryAddress(city, street, building_number)
    shipment_data = (tracking_code, description, weight, delivery_fee, destination)

    if shipment_type is ExpressShipment:
        extra_fee = _read_decimal("Extra Fee (EGP)", allow_zero=True)
        return ExpressShipment(*shipment_data, extra_fee)
    if shipment_type is InternationalShipment:
        country = _read_text("Destination Country")
        customs_fee = _read_decimal("Customs Fee (EGP)", allow_zero=True)
        return InternationalShipment(*shipment_data, country, customs_fee)
    return StandardShipment(*shipment_data)


# Main console application
def main():
    center = DeliveryCenter(_read_text("Enter Delivery Center Name"))
    for shipment_type in (StandardShipment, ExpressShipment, InternationalShipment):
        shipment = _read_shipment(shipment_type)
        if center.AddShipment(shipment):
            print("Shipment Added Successfully.")

    center.PrintAllShipments()

    tracking_code = _read_text("\nEnter a tracking code to search")
    found_shipment = center.indexer(tracking_code)
    if found_shipment is None:
        print("Shipment not found.")
    else:
        print(f"Shipment found: {found_shipment.TrackingCode} - {found_shipment.Description}")
        found_shipment.PrintShipment()

    while True:
        tracking_code = _read_text("\nEnter a tracking code to remove")
        if center.RemoveShipment(tracking_code):
            print(f"Shipment {tracking_code} removed successfully.")
            break
        print("Shipment not found.")

    print("\nRemaining Shipments")
    center.PrintAllShipments()

    original = DeliveryAddress("Cairo", "Tahrir Street", 15)
    copied_address = copy(original)
    copied_address.BuildingNumber = 20
    print("\nDelivery Address Copy Demo")
    print(f"Original address: {original.GetFullAddress()}")
    print(f"Copied address:   {copied_address.GetFullAddress()}")


if __name__ == "__main__":
    main()
