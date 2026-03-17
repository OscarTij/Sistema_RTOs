# Importacion de librerias
import ujson
import uasyncio as asyncio
from machine import Pin, disable_irq, enable_irq, ADC, Timer, TouchPad, PWM
import micropython
import bluetooth
from BLE import BLEUART
from neopixel import NeoPixel

# Configuracion de memoria para errores
micropython.alloc_emergency_exception_buf(100)

# Inicializacion del bluetooth
instanciaBLE=bluetooth.BLE()
nombre="oscar_ble"
bleUART=BLEUART(instanciaBLE,nombre)


# Configuracion Touchpads
TOUCHPAD_INCREASE_PIN = 3
TOUCHPAD_DECREASE_PIN = 2

tp_increase = TouchPad(Pin(TOUCHPAD_INCREASE_PIN))
tp_decrease = TouchPad(Pin(TOUCHPAD_DECREASE_PIN))

# Constantes
PWM_PIN = 21
BTN_SAVE_ON_PIN = 40
BTN_SAVE_OFF_PIN = 1
ADC_PIN = 4
BTN_PIN_12 = 12
BTN_PIN_5 = 5


ADC_TIMER_PERIOD = 1000
MICROVOLTS_TO_VOLTS = 1000000
PWM_FREQ = 15000
BASELINE_INCREASE_TP = tp_increase.read()
THRESHOLD_INCREASE_TP = BASELINE_INCREASE_TP * 2
BASELINE_DECREASE_TP = tp_decrease.read()
THRESHOLD_DECREASE_TP = BASELINE_DECREASE_TP * 2
PWM_PERIOD_TIMER = 50


EV_SAVE_BIT = 0
EV_NOSAVE_BIT = 1
EV_TIMER_ADC_BIT = 2
EV_TIMER_PWM_BIT = 3
EV_BLUETOOTH_BIT = 4


# Variables y banderas
_events = 0
data = {"ADC1":[], "ADC2":[]}
save_status = False
increase = 1
decrease = 1
duty = 512
command_reiceved = ""
new_command = False

# Objetos
adc = ADC(Pin(ADC_PIN))
pwm = PWM(Pin(PWM_PIN), PWM_FREQ)
btn_save = Pin(BTN_SAVE_ON_PIN, Pin.IN, Pin.PULL_UP)
btn_nosave = Pin(BTN_SAVE_OFF_PIN, Pin.IN, Pin.PULL_UP)
timer_adc = Timer(0)
timer_pwm = Timer(1)
btn_12 = Pin(BTN_PIN_12, Pin.IN, Pin.PULL_UP)
btn_5 = Pin(BTN_PIN_5, Pin.IN, Pin.PULL_UP)
np = NeoPixel(Pin(48, Pin.OUT), 1)

# Mapeo registro
_src_to_bit = {
    id(btn_save) : EV_SAVE_BIT,
    id(btn_nosave) : EV_NOSAVE_BIT,
    id(timer_adc) : EV_TIMER_ADC_BIT,
    id(timer_pwm) : EV_TIMER_PWM_BIT,
    id(bleUART) : EV_BLUETOOTH_BIT,
}

# Funcion de interrupcion
def isr_event(src):
    global _events
    bit = _src_to_bit.get(id(src), None)
    if bit is not None:
        _events |= (1 << bit)
        
# def recepcionBLE(uart):    
#     global command_reiceved, new_command, _events
#     _events |= (1 << _src_to_bit.get(id(uart), None))
#     command_reiceved = bleUART.read().decode().strip()
#     new_command = True
#     bleUART.write("Comando recibido\n")
    

        
# Configuracion de interrupcion
btn_save.irq(trigger=Pin.IRQ_FALLING, handler=isr_event)
btn_nosave.irq(trigger=Pin.IRQ_FALLING, handler=isr_event)
timer_adc.init(period=ADC_TIMER_PERIOD, mode=Timer.PERIODIC, callback=isr_event)
timer_pwm.init(period=PWM_PERIOD_TIMER, mode=Timer.PERIODIC, callback=isr_event)
bleUART.irq(handler=isr_event)

# Funciones
def process_command_led(command_reiceved):
    if command_reiceved == "rojo":
        np[0] = (255,0,0);
        np.write();
        return "LED rojo encendido"
    elif command_reiceved == "verde":
        np[0] = (0,255,0);
        np.write();
        return "LED verde encendido"
    elif command_reiceved == "azul":
        np[0] = (0,0,255);
        np.write();
        return "LED azul encendido"
    elif command_reiceved == "blanco":
        np[0] = (255,255,255);
        np.write();
        return "LED blanco encendido"
    elif command_reiceved == "off":
        np[0] = (0,0,0);
        np.write();
        return "LED apagado"
    else:
        return "Formato RGB inválido"
    

async def task_event_dispatcher():
    global _events, save_status, increase, decrease, duty, THRESHOLD_DECREASE_TP, THRESHOLD_INCREASE_TP, command_reiceved, new_command
    while True :
        if _events:
            st = disable_irq()
            temp_register = _events
            _events = 0
            enable_irq(st)
            
            if temp_register & (1 << EV_SAVE_BIT):
                save_status = True
                
                
            if temp_register & (1 << EV_NOSAVE_BIT):
                save_status = False
                
                
            if temp_register & (1 << EV_TIMER_ADC_BIT):
                if (save_status):
                    with open("ADC_measures.json", "w") as file:
                        ujson.dump(data, file)
                    vin = adc.read_uv() / MICROVOLTS_TO_VOLTS
                    data["ADC1"].append(vin)
                    print(f"Vin: {vin} V")
                else:
                    print("No")
                    
                    
            if temp_register & (1 << EV_TIMER_PWM_BIT):
                increase = tp_increase.read()
                decrease = tp_decrease.read()
                
                if increase >= THRESHOLD_INCREASE_TP:
                    duty += 1
                    if duty >= 1023:
                        duty = 1023
                        
                if decrease >= THRESHOLD_DECREASE_TP:
                    duty -= 1
                    if duty <= 0:
                        duty = 0
                        
                if decrease >= THRESHOLD_DECREASE_TP and increase >= THRESHOLD_INCREASE_TP:
                    duty = 512
                        
                pwm.duty(duty)
                print(duty)
            
            if temp_register & (1 << EV_BLUETOOTH_BIT):
                command_reiceved = bleUART.read().decode().strip()

                print(f"Procesando comando: {command_reiceved}")
                result = process_command_led(command_reiceved)
                bleUART.write(result + '\n')
                new_command = False  # Resetear bandera
        
                
        await asyncio.sleep_ms(10)



# Funcion principal
async def main():
    asyncio.create_task(task_event_dispatcher())
    while True:
        await asyncio.sleep_ms(300)
        
try:
    asyncio.run(main())
except KeyboardInterrupt:
    pwm.deinit()
    timer_adc.deinit()
    timer_pwm.deinit()
    bleUART.close()
    np[0] = (0,0,0);
    np.write();
    print("Bye")