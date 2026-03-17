# Sistema tipo RTOS basado en eventos en ESP32 usando MicroPython

Este proyecto implementa un **sistema ligero estilo RTOS basado en eventos** en el **ESP32 usando MicroPython**.  
La arquitectura combina **interrupciones de hardware, banderas de eventos y tareas asíncronas (`uasyncio`)** para gestionar múltiples periféricos y eventos del sistema en tiempo real.

El sistema demuestra cómo las aplicaciones embebidas pueden estructurarse utilizando un **patrón de despachador de eventos**, similar al que se encuentra comúnmente en los **Sistemas Operativos de Tiempo Real (RTOS)** tradicionales.

## Descripción general del proyecto

El sistema integra múltiples periféricos del ESP32 e interfaces de comunicación, incluyendo:

- Sensores táctiles
- Control PWM
- Adquisición de señales analógicas (ADC)
- Bluetooth Low Energy (BLE)
- LED RGB NeoPixel
- Botones de hardware
- Registro de datos en JSON

Todos los eventos del sistema son procesados a través de una **tarea central de despacho de eventos**, que maneja los eventos generados por interrupciones y temporizadores.

## Arquitectura del sistema

La arquitectura se basa en un **registro de eventos** donde cada fuente de interrupción establece un bit específico.

### Componentes principales

1. **Fuentes de interrupción**
   - Botones de hardware
   - Temporizadores
   - Comunicación BLE
   - Sensores táctiles

2. **Registro de eventos**
   - Una máscara de bits que almacena los eventos pendientes activados por interrupciones.

3. **Tarea despachadora de eventos**
   - Una tarea asíncrona (`uasyncio`) que procesa eventos y ejecuta las acciones correspondientes.

4. **Manejadores de periféricos**
   - Control PWM
   - Medición ADC
   - Control del LED
   - Procesamiento de comandos BLE

## Fuentes de eventos

El sistema incluye varias fuentes de eventos basadas en interrupciones:

- Botón para guardar datos
- Botón para detener el guardado de datos
- Temporizador periódico de muestreo ADC
- Temporizador de actualización PWM
- Recepción de comandos BLE

Cada fuente establece una **bandera de bit** dentro del registro de eventos, permitiendo que el despachador procese los eventos de manera eficiente.

## Funcionalidades implementadas

### Control PWM mediante sensores táctiles

Se utilizan dos sensores táctiles capacitivos para controlar el ciclo de trabajo (duty cycle) del PWM:

- Incrementar el ciclo de trabajo
- Disminuir el ciclo de trabajo

Si ambos sensores se activan simultáneamente, el PWM se reinicia a un valor por defecto.

### Adquisición de señal analógica

El ESP32 lee periódicamente una entrada analógica utilizando el módulo ADC.

- Las mediciones se convierten a voltios
- Los datos se almacenan en memoria
- Cuando está habilitado, las mediciones se escriben en un archivo JSON (`ADC_measures.json`)

### Comunicación Bluetooth

El sistema expone una **interfaz BLE UART** que permite a dispositivos externos enviar comandos.

Los comandos soportados controlan el color del LED NeoPixel:

- `rojo`
- `verde`
- `azul`
- `blanco`
- `off`

El sistema responde con un mensaje de confirmación después de procesar el comando.

### Control de LED RGB

Se utiliza un LED NeoPixel para proporcionar retroalimentación visual.  
El color del LED se controla mediante comandos BLE.

### Registro de datos

Las mediciones del ADC pueden almacenarse en un archivo JSON cuando el modo de guardado está habilitado utilizando los botones de hardware.

Ejemplo de estructura:

```json
{
  "ADC1": [],
  "ADC2": []
}