"""
PROBLEMA: usar una lista comun (list) en escenarios concurrentes.

Este archivo agrupa 2 casos:

1) Buffer de eventos con un "hueco" explicito entre leer la posicion
   y escribir en ella -> demuestra perdida real de datos.
2) Cola de tareas usando pop(0) con patron "verificar y sacar"
   (check-then-act) -> demuestra condicion de carrera / errores.

Ejecutar varias veces para ver que el resultado NO es consistente.
"""

import threading
import time


# ============================================================
# CASO 1: Buffer de eventos -> perdida de datos por indice compartido
# ============================================================

class EventBufferInseguro:
    def __init__(self, capacidad):
        # PROBLEMA:
        # Un arreglo/lista con un indice compartido no protege
        # la secuencia "leer indice -> escribir -> actualizar indice".
        self.events = [None] * capacidad
        self.next_index = 0

    def add_event(self, event):
        idx = self.next_index          # 1. LEE la posicion actual
        time.sleep(0)                  # 2. cede el control (hueco de tiempo)
        self.events[idx] = event       # 3. ESCRIBE usando esa posicion
        self.next_index = idx + 1      # 4. actualiza el contador

    def size_real(self):
        return sum(1 for e in self.events if e is not None)


def demo_buffer_inseguro(num_threads=10, eventos_por_hilo=1_000):
    buffer = EventBufferInseguro(num_threads * eventos_por_hilo)

    def productor(pid):
        for j in range(eventos_por_hilo):
            buffer.add_event(f"Productor-{pid}-Evento-{j}")

    hilos = [threading.Thread(target=productor, args=(i,)) for i in range(num_threads)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    esperado = num_threads * eventos_por_hilo
    real = buffer.size_real()
    return esperado, real


# ============================================================
# CASO 2: Cola de tareas -> check-then-act sin proteccion
# ============================================================

class TaskBufferInseguro:
    def __init__(self, total_tareas=2000):
        self.tasks = [f"Task-{i}" for i in range(total_tareas)]
        self.errores = 0
        self.lock_solo_para_contar_error = threading.Lock() 
        
    def get_task(self):
        if len(self.tasks) > 0:
            time.sleep(0.0001)  # simula el hueco entre "verificar" y "sacar"
            try:
                return self.tasks.pop(0)
            except IndexError:
                with self.lock_solo_para_contar_error:
                    self.errores += 1
                return None
        return None


def demo_cola_insegura(num_workers=8, total_tareas=2000):
    buffer = TaskBufferInseguro(total_tareas)
    procesadas = []
    lock_lista_resultado = threading.Lock()

    def worker():
        while True:
            t = buffer.get_task()
            if t is None:
                break
            with lock_lista_resultado:
                procesadas.append(t)

    hilos = [threading.Thread(target=worker) for _ in range(num_workers)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    return total_tareas, len(procesadas), buffer.errores


if __name__ == "__main__":
    print("=" * 60)
    print("CASO 1: buffer de eventos con lista comun (indice compartido)")
    print("=" * 60)
    for intento in range(3):
        esperado, real = demo_buffer_inseguro(num_threads=10, eventos_por_hilo=1_000)
        estado = "OK" if esperado == real else "FALLO (eventos sobrescritos/perdidos)"
        print(f"  Intento {intento+1}: esperado={esperado:>6}  real={real:>6}  -> {estado}")

    print()
    print("=" * 60)
    print("CASO 2: cola de tareas con lista comun (pop(0) check-then-act)")
    print("=" * 60)
    for intento in range(3):
        total, procesadas, errores = demo_cola_insegura(num_workers=8, total_tareas=2000)
        estado = "OK" if errores == 0 else "FALLO (race condition detectada)"
        print(f"  Intento {intento+1}: total={total:>5}  procesadas={procesadas:>5}  errores_capturados={errores:>3} -> {estado}")