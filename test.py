from abc import abstractmethod, ABC



class Car(ABC):

    @abstractmethod
    def get_info(self):
        pass

class Bike(ABC):

    @abstractmethod
    def get_info(self):
        pass

class ElectroBike(ABC):

    @abstractmethod
    def get_info(self):
        pass



# EcoDrive


class EcoCar(Car):

    def get_info(self):
        return "Eco Sedan Gibrid"
    

class EcoBike(Car):

    def get_info(self):
        return "Eco City Bike"

class EcoElectroBike(Car):

    def get_info(self):
        return "Eco Electric Bike"
    

#SportX



class SportCar(Car):

    def get_info(self):
        return "Sport Coupe V8"
    

class SportBike(Car):

    def get_info(self):
        return "Sport Racing Bike"

class SportElectroBike(Car):

    def get_info(self):
        return "Sport Electric Scooter Pro"
    



#Abcstract factory


class Production(ABC):

    @abstractmethod
    def production_car(self):
        pass

    @abstractmethod
    def production_bike(self):
        pass
    
    @abstractmethod
    def production_electro_bike(self):
        pass


class ProductionEcoVehicle(Production):


    def production_bike(self):
        return EcoBike()
    
    def production_car(self):
        return EcoCar()
    
    def production_electro_bike(self):
        return EcoElectroBike()
    


class ProductionSportVehicle(Production):

    def production_bike(self):
        return SportBike()
    
    def production_car(self):
        return SportCar()
    
    def production_electro_bike(self):
        return SportElectroBike()
    
    

def show_setup(factory : Production):

    car = factory.production_car()
    bike = factory.production_bike()
    electro_bike = factory.production_electro_bike()


    print(f"Car: {car.get_info()}")
    print(f"Bike: {bike.get_info()}")
    print(f"ElectroBike: {electro_bike.get_info()}")



def main():



    brand = input("Chose brand: ")

    if brand == "EcoDrive":
        factory = ProductionEcoVehicle()
    elif brand == "SportX":
        factory = ProductionSportVehicle()

    else:
        print("Unknown brand")