import json
import os
from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Union, Optional, Any
from functools import reduce

# CLASES ABSTRACTAS
class ICrud(ABC):
    @abstractmethod
    def crear(self) -> bool: pass
    @abstractmethod
    def leer(self, cedula: Optional[str] = None) -> List[Dict[str, Any]]: pass
    @abstractmethod
    def actualizar(self, cedula: str) -> bool: pass
    @abstractmethod
    def eliminar(self, cedula: str) -> bool: pass

# DECORADORES
def validar(func):
    def wrapper(*args, **kwargs) -> Optional[bool]:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"Error: {e}")
            return None
    return wrapper

def log(func):
    def wrapper(self, *args, **kwargs) -> Any:
        print(f"Ejecutando: {func.__name__}")
        return func(self, *args, **kwargs)
    return wrapper

# GESTOR DE ARCHIVOS
class Archivo:
    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        if not os.path.exists(nombre):
            self.guardar([])
    
    def leer(self) -> List[Dict[str, Any]]:
        try:
            with open(self.nombre, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def guardar(self, datos: List[Dict[str, Any]]) -> bool:
        try:
            with open(self.nombre, 'w', encoding='utf-8') as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False

# CLASES PRINCIPALES
class Empleado:
    VALIDACION: Tuple[int, int, float] = (10, 2, 0.0)
    
    def __init__(self, cedula: str, nombre: str, sueldo: float, departamento: str, cargo: str) -> None:
        if not cedula or len(cedula) != self.VALIDACION[0] or not cedula.isdigit():
            raise ValueError("Cédula debe tener 10 dígitos")
        if not nombre or len(nombre.strip()) < self.VALIDACION[1]:
            raise ValueError("Nombre muy corto")
        if float(sueldo) <= self.VALIDACION[2]:
            raise ValueError("Sueldo debe ser mayor a 0")
        
        self.cedula = cedula
        self.nombre = nombre.strip().title()
        self.sueldo = round(float(sueldo), 2)
        self.departamento = departamento.strip().title()
        self.cargo = cargo.strip().title()
    
    def info(self) -> Tuple[str, str, float, str]:
        return (self.nombre, self.departamento, self.sueldo, self.cargo)
    
    def to_dict(self) -> Dict[str, Union[str, float]]:
        return {
            "cedula": self.cedula, "nombre": self.nombre, "sueldo": self.sueldo,
            "departamento": self.departamento, "cargo": self.cargo
        }
    
    @classmethod
    def from_dict(cls, datos: Dict[str, Any]) -> 'Empleado':
        return cls(datos["cedula"], datos["nombre"], datos["sueldo"], 
                  datos["departamento"], datos["cargo"])

class DetalleNomina:
    CONSTANTES: Tuple[float, float, float] = (0.05, 50.0, 20.0)  # (prestamo_bancario%, bono, prestamo_empresa)
    
    def __init__(self, id: int, empleado: Empleado) -> None:
        self.id = id
        self.empleado = empleado
        self.sueldo = empleado.sueldo
        self.bono = self.CONSTANTES[1]
        self.prestamo_empresa = self.CONSTANTES[2]
        
        # Funciones anidadas para cálculos
        def calcular_ingresos() -> float:
            def sumar(a: float, b: float) -> float:
                return round(a + b, 2)
            return sumar(self.sueldo, self.bono)
        
        def calcular_prestamo() -> float:
            def porcentaje(base: float, pct: float) -> float:
                return round(base * pct, 2)
            return porcentaje(self.sueldo, self.CONSTANTES[0])
        
        def calcular_descuentos(prestamo: float) -> float:
            def sumar_desc(a: float, b: float) -> float:
                return round(a + b, 2)
            return sumar_desc(prestamo, self.prestamo_empresa)
        
        self.ingresos = calcular_ingresos()
        self.prestamo_bancario = calcular_prestamo()
        self.descuentos = calcular_descuentos(self.prestamo_bancario)
        self.neto = round(self.ingresos - self.descuentos, 2)
    
    def resumen(self) -> Tuple[float, float, float]:
        return (self.ingresos, self.descuentos, self.neto)
    
    def to_dict(self) -> Dict[str, Union[str, int, float]]:
        return {
            "id": self.id, "empleado": self.empleado.nombre, "cedula": self.empleado.cedula,
            "departamento": self.empleado.departamento, "sueldo": self.sueldo, "bono": self.bono,
            "ingresos": self.ingresos, "prestamo_bancario": self.prestamo_bancario,
            "prestamo_empresa": self.prestamo_empresa, "descuentos": self.descuentos, "neto": self.neto
        }

class Nomina:
    FORMATO: Tuple[int, str] = (6, "YYYYMM")
    
    def __init__(self, id: int, periodo: str) -> None:
        if not periodo or len(periodo) != self.FORMATO[0] or not periodo.isdigit():
            raise ValueError(f"Formato debe ser {self.FORMATO[1]}")
        
        self.id = id
        self.periodo = periodo
        self.detalles: List[DetalleNomina] = []
        self.totales: Dict[str, float] = {"ingresos": 0.0, "descuentos": 0.0, "neto": 0.0}
    
    # CLASE ANIDADA
    class Stats:
        def __init__(self, nomina: 'Nomina') -> None:
            self.nomina = nomina
        
        def analizar(self) -> Dict[str, Any]:
            if not self.nomina.detalles:
                return {"error": "Sin datos"}
            
            # FUNCIONES ANIDADAS
            def promedios() -> Dict[str, float]:
                def prom(valores: List[float]) -> float:
                    return sum(valores) / len(valores)
                sueldos = [d.sueldo for d in self.nomina.detalles]
                netos = [d.neto for d in self.nomina.detalles]
                return {"prom_sueldos": round(prom(sueldos), 2), "prom_netos": round(prom(netos), 2)}
            
            def extremos() -> Dict[str, Dict[str, Union[str, float]]]:
                mayor = max(self.nomina.detalles, key=lambda d: d.neto)
                menor = min(self.nomina.detalles, key=lambda d: d.neto)
                return {
                    "mayor_neto": {"nombre": mayor.empleado.nombre, "valor": mayor.neto},
                    "menor_neto": {"nombre": menor.empleado.nombre, "valor": menor.neto}
                }
            
            # PROGRAMACIÓN FUNCIONAL
            total = len(self.nomina.detalles)
            
            # REDUCE
            total_neto = reduce(lambda a, d: a + d.neto, self.nomina.detalles, 0.0)
            total_prestamos = reduce(lambda a, d: a + d.prestamo_bancario, self.nomina.detalles, 0.0)
            
            # MAP
            sueldos_map = list(map(lambda d: d.sueldo, self.nomina.detalles))
            netos_map = list(map(lambda d: d.neto, self.nomina.detalles))
            
            # FILTER
            alto_sueldo = list(filter(lambda d: d.sueldo > 1000, self.nomina.detalles))
            alto_neto = list(filter(lambda d: d.neto > 800, self.nomina.detalles))
            
            # COMPREHENSIONS
            departamentos = {d.empleado.departamento for d in self.nomina.detalles}
            depto_count = {dp: len([d for d in self.nomina.detalles if d.empleado.departamento == dp]) 
                          for dp in departamentos}
            
            # TUPLAS
            rangos: List[Tuple[str, int]] = [
                ("< $500", len([d for d in self.nomina.detalles if d.sueldo < 500])),
                ("$500-1000", len([d for d in self.nomina.detalles if 500 <= d.sueldo < 1000])),
                ("> $1000", len([d for d in self.nomina.detalles if d.sueldo >= 1000]))
            ]
            
            return {
                "total_empleados": total,
                "total_neto": round(total_neto, 2),
                "total_prestamos": round(total_prestamos, 2),
                "promedios": promedios(),
                "extremos": extremos(),
                "sueldo_alto": len(alto_sueldo),
                "neto_alto": len(alto_neto),
                "departamentos": list(departamentos),
                "depto_count": depto_count,
                "rangos_salariales": dict(rangos),
                "listas": {"sueldos": sueldos_map, "netos": netos_map}
            }
    
    def agregar(self, empleado: Empleado) -> None:
        detalle = DetalleNomina(len(self.detalles) + 1, empleado)
        self.detalles.append(detalle)
        self.totales = {
            "ingresos": sum([d.ingresos for d in self.detalles]),
            "descuentos": sum([d.descuentos for d in self.detalles]),
            "neto": sum([d.neto for d in self.detalles])
        }
    
    def resumen(self) -> Tuple[int, float, float, float]:
        return (len(self.detalles), self.totales["ingresos"], 
                self.totales["descuentos"], self.totales["neto"])
    
    def estadisticas(self) -> 'Stats':
        return self.Stats(self)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "periodo": self.periodo, "totales": self.totales,
            "cantidad": len(self.detalles), "detalles": [d.to_dict() for d in self.detalles]
        }

# CRUD
class CrudEmpleados(ICrud):
    def __init__(self, archivo: str = "empleados.json") -> None:
        self.archivo = Archivo(archivo)
        self.departamentos: Tuple[str, ...] = ("RH", "Contabilidad", "Ventas", "Sistemas", "Producción")
    
    @validar
    @log
    def crear(self) -> bool:
        print("\n=== CREAR EMPLEADO ===")
        cedula = input("Cédula (10 dígitos): ").strip()
        
        if self.archivo.leer() and any(e["cedula"] == cedula for e in self.archivo.leer()):
            print("Error: Cédula ya existe")
            return False
        
        nombre = input("Nombre: ").strip()
        sueldo = float(input("Sueldo: "))
        print(f"Departamentos: {', '.join(self.departamentos)}")
        departamento = input("Departamento: ").strip()
        cargo = input("Cargo: ").strip()
        
        empleado = Empleado(cedula, nombre, sueldo, departamento, cargo)
        empleados = self.archivo.leer()
        empleados.append(empleado.to_dict())
        
        if self.archivo.guardar(empleados):
            print(f"Empleado {nombre} creado")
            return True
        return False
    
    def leer(self, cedula: Optional[str] = None) -> List[Dict[str, Any]]:
        datos = self.archivo.leer()
        return [e for e in datos if e["cedula"] == cedula] if cedula else datos
    
    @log
    def actualizar(self, cedula: str) -> bool:
        empleados = self.archivo.leer()
        for i, emp in enumerate(empleados):
            if emp["cedula"] == cedula:
                print(f"Actualizando: {emp['nombre']}")
                nombre = input(f"Nombre [{emp['nombre']}]: ") or emp['nombre']
                sueldo = input(f"Sueldo [{emp['sueldo']}]: ") or emp['sueldo']
                
                emp.update({"nombre": nombre.title(), "sueldo": float(sueldo)})
                empleados[i] = emp
                return self.archivo.guardar(empleados)
        return False
    
    @log
    def eliminar(self, cedula: str) -> bool:
        empleados = self.archivo.leer()
        filtrados = [e for e in empleados if e["cedula"] != cedula]
        return self.archivo.guardar(filtrados) if len(filtrados) < len(empleados) else False
    
    def listar(self) -> None:
        empleados = self.leer()
        if not empleados:
            print("Sin empleados")
            return
        
        print("\n" + "="*80)
        print("EMPLEADOS")
        print("-"*80)
        for emp in sorted(empleados, key=lambda e: e['nombre']):
            print(f"{emp['nombre']:<20} {emp['departamento']:<15} ${emp['sueldo']:>8.2f}")
        
        sueldos = [e['sueldo'] for e in empleados]
        print(f"\nTotal: {len(empleados)} | Promedio: ${sum(sueldos)/len(sueldos):.2f}")

# GENERADOR
class GeneradorNominas:
    def __init__(self) -> None:
        self.crud = CrudEmpleados()
    
    @log
    def generar(self, periodo: str) -> Optional[Nomina]:
        empleados_data = self.crud.leer()
        if not empleados_data:
            print("Sin empleados")
            return None
        
        nomina = Nomina(1, periodo)
        for emp_data in empleados_data:
            empleado = Empleado.from_dict(emp_data)
            nomina.agregar(empleado)
        
        archivo_nomina = Archivo(f"nomina_{periodo}.json")
        if archivo_nomina.guardar([nomina.to_dict()]):
            print(f"Nómina {periodo} generada")
            resumen = nomina.resumen()
            print(f"Empleados: {resumen[0]} | Neto total: ${resumen[3]:.2f}")
            return nomina
        return None
    
    def cargar(self, periodo: str) -> Optional[Nomina]:
        try:
            archivo = Archivo(f"nomina_{periodo}.json")
            data = archivo.leer()[0]
            nomina = Nomina(data["id"], data["periodo"])
            
            for det in data["detalles"]:
                emp = Empleado(det["cedula"], det["empleado"], det["sueldo"], 
                              det["departamento"], "Empleado")
                nomina.agregar(emp)
            return nomina
        except:
            return None

# SISTEMA PRINCIPAL
def menu():
    crud = CrudEmpleados()
    gen = GeneradorNominas()
    
    while True:
        print("\n=== SISTEMA NÓMINAS ===")
        print("1. Empleados  2. Generar Nómina  3. Ver Nómina  4. Stats  5. Salir")
        op = input("Opción: ")
        
        if op == "1":
            while True:
                print("\n1. Crear  2. Listar  3. Actualizar  4. Eliminar  5. Volver")
                sub = input("Opción: ")
                if sub == "1": crud.crear()
                elif sub == "2": crud.listar()
                elif sub == "3": 
                    ced = input("Cédula: ")
                    crud.actualizar(ced)
                elif sub == "4":
                    ced = input("Cédula: ")
                    crud.eliminar(ced)
                elif sub == "5": break
                input("Enter...")
        
        elif op == "2":
            periodo = input("Periodo (YYYYMM): ")
            gen.generar(periodo)
        
        elif op == "3":
            periodo = input("Periodo (YYYYMM): ")
            nomina = gen.cargar(periodo)
            if nomina:
                print(f"\nNÓMINA {periodo}")
                print("-"*50)
                for det in nomina.detalles:
                    print(f"{det.empleado.nombre:<20} ${det.neto:>8.2f}")
                print(f"TOTAL: ${nomina.totales['neto']:>8.2f}")
            else:
                print("Nómina no encontrada")
        
        elif op == "4":
            periodo = input("Periodo (YYYYMM): ")
            nomina = gen.cargar(periodo)
            if nomina:
                stats = nomina.estadisticas().analizar()
                print("\nESTADÍSTICAS:")
                for k, v in stats.items():
                    if k not in ['listas']:
                        print(f"{k}: {v}")
            else:
                print("Nómina no encontrada")
        
        elif op == "5":
            break
        
        input("Enter...")

if __name__ == "__main__":
    menu()