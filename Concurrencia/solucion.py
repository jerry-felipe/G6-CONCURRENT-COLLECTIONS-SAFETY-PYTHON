"""
SOLUCION: usar queue.Queue, una estructura concurrente de la
biblioteca estandar de Python, en lugar de una lista comun.

Mismos 2 casos que el archivo de problema, para poder comparar
directamente los resultados:

1) Buffer de eventos -> ya no se pierde ningun evento.
2) Cola de tareas -> get_nowait() maneja la ausencia de tareas
   de forma segura, sin condiciones de carrera.
"""

import threading
import queue


# ============================================================
# CASO 1: Buffer de eventos -> queue.Queue como buffer seguro
# ============================================================

class EventBufferSeguro:
    def __init__(self):
        # SOLUCION:
        # Queue esta disenada para que varios hilos puedan
        # insertar elementos sin corromper el estado interno.
        self.events = queue.Queue()

    def add_event(self, event):
        self.events.put(event)

    def size(self):
        return self.events.qsize()


def demo_buffer_seguro(num_threads=10, eventos_por_hilo=1_000):
    buffer = EventBufferSeguro()

    def productor(pid):
        for j in range(eventos_por_hilo):
            buffer.add_event(f"Productor-{pid}-Evento-{j}")

    hilos = [threading.Thread(target=productor, args=(i,)) for i in range(num_threads)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()

    esperado = num_threads * eventos_por_hilo
    real = buffer.size()
    return esperado, real


# ============================================================
# CASO 2: Cola de tareas -> queue.Queue como cola segura
# ============================================================

class TaskBufferSeguro:
    def __init__(self, total_tareas=2000):
        self.tasks = queue.Queue()
        for i in range(total_tareas):
            self.tasks.put(f"Task-{i}")

    def get_task(self):
        try:
            return self.tasks.get_nowait()
        except queue.Empty:
            return None


def demo_cola_segura(num_workers=8, total_tareas=2000):
    buffer = TaskBufferSeguro(total_tareas)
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

    return total_tareas, len(procesadas)


if __name__ == "__main__":
    print("=" * 60)
    print("CASO 1: buffer de eventos con queue.Queue (solucion)")
    print("=" * 60)
    for intento in range(3):
        esperado, real = demo_buffer_seguro(num_threads=10, eventos_por_hilo=1_000)
        estado = "OK" if esperado == real else "FALLO"
        print(f"  Intento {intento+1}: esperado={esperado:>6}  real={real:>6}  -> {estado}")

    print()
    print("=" * 60)
    print("CASO 2: cola de tareas con queue.Queue (solucion)")
    print("=" * 60)
    for intento in range(3):
        total, procesadas = demo_cola_segura(num_workers=8, total_tareas=2000)
        estado = "OK" if total == procesadas else "FALLO"
        print(f"  Intento {intento+1}: total={total:>5}  procesadas={procesadas:>5} -> {estado}")