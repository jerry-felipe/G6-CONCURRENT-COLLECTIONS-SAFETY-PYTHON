<p align="center">
  <img src="G6-CONCURRENT-COLLECTIONS-SAFETY.png" alt="G6-CONCURRENT-COLLECTIONS-SAFETY" width="100%">
</p>

# G6-CONCURRENT-COLLECTIONS-SAFETY-PYTHON
Python concurrency demo showing why regular lists are unsafe as shared queues and how queue.Queue provides thread-safe task processing across multiple workers.

# Python Concurrent Queue Safety

Proyecto demostrativo en **Python** que explica por qué utilizar una lista convencional como cola compartida puede generar problemas cuando varios hilos intentan consumir elementos simultáneamente.

El proyecto reproduce el problema utilizando una `list` y posteriormente implementa la solución mediante `queue.Queue`, una estructura diseñada para comunicación segura entre hilos.

## Objetivo

Demostrar de forma práctica cómo una estructura aparentemente simple puede producir condiciones de carrera cuando varios threads ejecutan operaciones relacionadas sobre ella al mismo tiempo.

El proyecto permite observar:

* Acceso concurrente a una lista compartida.
* Condiciones de carrera.
* Operaciones no atómicas de verificación y extracción.
* Posibles errores `IndexError`.
* Uso de `queue.Queue`.
* Procesamiento seguro mediante múltiples workers.

## Problema

El ejemplo utiliza una lista convencional como cola de tareas:

```python
self.tasks = [f"Task-{i}" for i in range(20)]
```

Los workers intentan obtener tareas mediante:

```python
if len(self.tasks) > 0:
    time.sleep(0.01)
    return self.tasks.pop(0)
```

El problema es que las operaciones:

```text
verificar si existen elementos
sacar el primer elemento
```

ocurren por separado.

Entre ambas operaciones otro hilo puede modificar la lista.

Por ejemplo:

```text
Thread A → comprueba que existe una tarea
Thread B → extrae la última tarea
Thread A → intenta ejecutar pop(0)
Thread A → IndexError
```

## Ejemplo problemático

La clase utilizada como buffer es:

```python
class TaskBuffer:

    def __init__(self):
        self.tasks = [f"Task-{i}" for i in range(20)]

    def get_task(self):
        if len(self.tasks) > 0:
            time.sleep(0.01)
            return self.tasks.pop(0)

        return None
```

El retraso:

```python
time.sleep(0.01)
```

ayuda a demostrar cómo otro hilo puede modificar la estructura entre la comprobación y la extracción.

El programa utiliza **5 workers** que intentan consumir las mismas tareas.

## Riesgo

Una lista común no proporciona una operación concurrente segura equivalente a:

```text
verificar y extraer
```

Por esta razón pueden producirse:

* condiciones de carrera;
* `IndexError`;
* comportamiento inconsistente;
* problemas difíciles de reproducir;
* errores dependientes del orden de ejecución de los hilos.

## Solución

La solución utiliza:

```python
import queue
```

y reemplaza la lista convencional por:

```python
self.tasks = queue.Queue()
```

Las tareas se agregan mediante:

```python
for i in range(20):
    self.tasks.put(f"Task-{i}")
```

Para obtener una tarea:

```python
def get_task(self):
    try:
        return self.tasks.get_nowait()
    except queue.Empty:
        return None
```

`queue.Queue` está diseñada específicamente para comunicación segura entre múltiples hilos.

## Ejemplo solucionado

```python
import queue
import threading


class TaskBuffer:

    def __init__(self):
        self.tasks = queue.Queue()

        for i in range(20):
            self.tasks.put(f"Task-{i}")

    def get_task(self):
        try:
            return self.tasks.get_nowait()
        except queue.Empty:
            return None


def worker(buffer):
    while True:

        task = buffer.get_task()

        if task is None:
            break

        print(
            f"{threading.current_thread().name} procesó {task}"
        )

        buffer.tasks.task_done()


def main():

    buffer = TaskBuffer()
    threads = []

    for i in range(5):

        thread = threading.Thread(
            target=worker,
            args=(buffer,),
            name=f"Worker-{i + 1}"
        )

        threads.append(thread)

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    print("Procesamiento finalizado correctamente.")


if __name__ == "__main__":
    main()
```

## Comparación

| Característica                      | `list` | `queue.Queue` |
| ----------------------------------- | ------ | ------------- |
| Almacenar elementos                 | Sí     | Sí            |
| Diseñada como cola concurrente      | No     | Sí            |
| Coordinación entre threads          | No     | Sí            |
| Manejo seguro al extraer            | No     | Sí            |
| Excepción controlada al estar vacía | No     | `queue.Empty` |
| Adecuada para workers concurrentes  | No     | Sí            |

## `get_nowait()`

La operación:

```python
self.tasks.get_nowait()
```

intenta obtener una tarea de forma segura.

Cuando la cola está vacía genera:

```python
queue.Empty
```

que puede manejarse de forma controlada:

```python
try:
    return self.tasks.get_nowait()
except queue.Empty:
    return None
```

Esto evita depender de una comprobación manual como:

```python
if len(self.tasks) > 0:
```

antes de retirar un elemento.

## Estructura sugerida

```text
python-concurrent-queue-safety/
│
├── README.md
└── src/
    ├── concurrent_structure_problem.py
    └── concurrent_structure_solution.py
```

## Ejecución

Ejecutar el ejemplo problemático:

```bash
python src/concurrent_structure_problem.py
```

Ejecutar la solución:

```bash
python src/concurrent_structure_solution.py
```

## Casos de uso

Una cola thread-safe puede utilizarse en escenarios como:

* procesamiento de tareas;
* workers;
* productores y consumidores;
* procesamiento de eventos;
* trabajos en segundo plano;
* buffers internos;
* pipelines concurrentes.

## Concepto principal

El problema no consiste únicamente en que varios hilos accedan a los mismos datos.

También importa que determinadas operaciones dependen unas de otras.

Este patrón:

```python
if len(self.tasks) > 0:
    return self.tasks.pop(0)
```

contiene dos operaciones independientes.

Otro hilo puede modificar la estructura entre ambas.

Una estructura concurrente protege precisamente estas operaciones críticas.

## Resultado del aprendizaje

Cuando una estructura de datos forma parte de un flujo concurrente, debe seleccionarse considerando el patrón de acceso de múltiples hilos.

Para una cola compartida entre workers, Python proporciona:

```python
queue.Queue
```

que ofrece operaciones diseñadas específicamente para este escenario.

## Idea clave

> Una estructura concurrente no solo guarda datos; protege las operaciones críticas que ocurren sobre esos datos.

## Tecnologías

* Python
* Multithreading
* `threading`
* `queue`
* `queue.Queue`
* Thread Safety
* Concurrent Programming

## Topics recomendados para GitHub

```text
python
concurrency
multithreading
thread-safety
queue
threading
race-condition
producer-consumer
data-structures
python-concurrency
```

## Autor

**Work Order IT**  
Soluciones tecnológicas, arquitectura de software y formación técnica para equipos de desarrollo.

Este repositorio forma parte de una iniciativa educativa orientada a explicar cómo la concurrencia en **Python 3.13** puede acelerar un sistema o volverlo impredecible cuando el estado compartido no se controla correctamente.

Website: [www.workorder-it.net](https://www.workorder-it.net)
