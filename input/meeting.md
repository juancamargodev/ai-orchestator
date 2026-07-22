# MVP

- **Portal Web Público:** Página de aterrizaje profesional con visualización de los alojamientos y sus detalles.
- **Motor de Reservas Directas:** Un flujo completo para que un cliente consulte disponibilidad en un calendario, seleccione fechas, reserve y pague en línea.
- **Integración con Pasarela de Pagos (BOLD):** Para procesar los pagos de forma segura.
- **Panel de Administración Sencillo:** Una vista de calendario para que el personal de Alas Glamping pueda ver todas las reservas (directas y, eventualmente, de OTAs) en un solo lugar.
- **Automatización del Formulario TRA (¡Prioridad!):** Tras una reserva exitosa, el sistema debe generar y enviar automáticamente el enlace del formulario TRA al correo del cliente.

### **Investigación:**

Alas Glamping es un emprendimiento de alojamiento rural ubicado en Guatavita, Cundinamarca, enfocado en ofrecer una experiencia de lujo conectada con la naturaleza. La empresa ha experimentado un crecimiento orgánico, pasando de ser una zona de camping a un negocio establecido con dos sedes. Con un equipo de aproximadamente 5 personas, se dirige a un público joven y de mediana edad (18-45 años).

El caso de estudio se enmarca en el sector de **Turismo y Hotelería**, un sector que ha sido profundamente impactado por la tecnología y donde la experiencia del cliente es el principal diferenciador. Siendo un pequeño emprendimiento (PyME), presenta desafíos y oportunidades muy diferentes a los de una gran corporación.

### Análisis:

En resumen, Alas Glamping se encuentra en un punto de inflexión crítico donde la adopción de una arquitectura de software moderna no es solo una mejora, sino una necesidad estratégica para escalar, profesionalizar su operación y enriquecer la experiencia que prometen a sus clientes.

### Desafíos:

 **Escalabilidad y Crecimiento:** La empresa ha evolucionado de "empezar de la nada" a gestionar dos sedes distintas. Este crecimiento introduce una complejidad operativa significativa. La gestión manual de reservas, disponibilidad, clientes y comunicación entre sedes es propensa a errores y se convierte en un cuello de botella que frena la expansión futura. Una arquitectura de software bien diseñada es fundamental para soportar y facilitar este crecimiento.

**Necesidad de Digitalizar la Experiencia del Cliente:** Su misión es crear "experiencias únicas" y "momentos inolvidables". El público objetivo (18-45 años) espera una interacción digital fluida en todo el ciclo de vida del cliente: descubrimiento, reserva en línea, pago, comunicación previa a la llegada, servicios durante la estancia y retroalimentación post-visita. La falta de un sistema integrado puede estar generando una brecha entre la experiencia física (que es su fortaleza) y la experiencia digital.

**Optimización de Operaciones para un Equipo Pequeño:** Con un equipo de solo 5 personas, la eficiencia es crucial. Las tareas administrativas repetitivas (confirmar reservas, responder preguntas frecuentes, procesar pagos) consumen un tiempo valioso que podría dedicarse a lo que ellos consideran su esencia: "consentir a nuestros huéspedes". Un sistema de software adecuado puede automatizar gran parte de este trabajo, liberando al personal para que se enfoque en la atención personalizada.

**Potencial de Generación de Valor a través de Datos:** Actualmente, es probable que la información de los clientes esté descentralizada o incluso no se registre sistemáticamente. Un sistema centralizado permitiría a Alas Glamping entender mejor a sus huéspedes: ¿quiénes son?, ¿cuándo reservan?, ¿qué servicios adicionales prefieren? Esta información es oro puro para crear ofertas personalizadas, campañas de marketing más efectivas y programas de fidelización.

### Perfil de la organización:

- **Misión y Visión:**
    - **Misión:** Ser un alojamiento rural que ofrece una experiencia personalizada, donde el lujo lo brinda la naturaleza, convirtiéndose en una "fábrica de momentos inolvidables y de experiencias únicas". Su enfoque es el servicio detallado y el amor por lo que hacen.
    - **Visión:** Consolidarse como un referente en el alojamiento rural en Guatavita, siendo reconocidos por su eslogan: "Alas Glamping, donde el verdadero lujo te lo brinda la naturaleza". Su visión implica un crecimiento sostenible que respeta y preserva el medio ambiente como pilar de su "magia y razón de ser".
- **Tamaño y Estructura:** Es un pequeño emprendimiento (PyME) que genera empleo local, con un equipo de aproximadamente 5 trabajadores. La estructura es horizontal y familiar, donde el equipo "día a día se convierte en una gran familia".
- **Sector Industrial:** Pertenece al sector de Turismo y Hotelería, específicamente en el nicho de mercado en auge del *Glamping* (camping glamuroso).
- **Clientes:** Su público objetivo son personas jóvenes y de mediana edad, en un rango de 18 a 45 años, que buscan experiencias que combinen naturaleza, confort y exclusividad.

### **Productos o Servicios:**

- Alojamiento en estructuras tipo Glamping con confort y vistas a la naturaleza.
- Experiencias personalizadas centradas en el entorno rural y el campo colombiano.
- Servicios de alimentación ("degustar comida deliciosa").
- Interacción con un entorno natural y animales de granja, como parte de la experiencia

### **Contexto Tecnológico (Situación AS-IS)**

- **Infraestructura Actual:**
    - **Hardware:** El equipo utiliza computadores portátiles y smartphones para todas las tareas de gestión y comunicación.
    - **Software y Plataformas:** Su ecosistema tecnológico es una composición de herramientas de propósito general, no integradas entre sí:
        - **Canales de Venta:** Usan OTAs (Online Travel Agencies) como Airbnb, Booking.com y Expedia para captar clientes. Su canal principal y preferido es el chat directo a través de **WhatsApp Business**, impulsado por campañas en redes sociales (Instagram, Facebook). También reciben algunas reservas por vía telefónica.
        - **Gestión de Reservas:** La operación es altamente manual. Utilizan **Hojas de Cálculo** (probablemente Google Sheets o Excel) para listar las reservas, **Google Calendar** para visualizar la ocupación y **Formularios de Google** para registrar datos específicos como la póliza de seguro.
        - **Comunicación con el Cliente:** La comunicación se centraliza en **WhatsApp** para mantener un trato personalizado. Las confirmaciones formales de reserva se envían manualmente por correo electrónico, utilizando la suite de **Google Workspace**.
- **Limitaciones y Desafíos:**
    - **Falta de Centralización:** La información crítica del negocio está fragmentada. Una reserva puede tener datos en una hoja de cálculo, una fecha en Google Calendar, detalles del cliente en un formulario y conversaciones importantes en un chat de WhatsApp. Esta fragmentación hace imposible tener una visión 360° del cliente o del estado del negocio en tiempo real.
    - **Alto Riesgo de Errores Humanos:** La gestión manual de la disponibilidad en múltiples canales (WhatsApp, Airbnb, Booking, etc.) y su registro en un calendario y una hoja de cálculo por separado es extremadamente propensa a errores como el *overbooking* (doble reserva para una misma fecha) o la pérdida de información de un cliente.
    - **Baja Eficiencia Operativa:** El personal invierte una cantidad significativa de tiempo en tareas administrativas repetitivas: copiar y pegar datos entre sistemas, enviar confirmaciones manuales, actualizar calendarios, etc. Este tiempo podría dedicarse a mejorar la experiencia del huésped en el lugar.
    - **Nula Escalabilidad del Sistema:** El modelo actual depende directamente del tiempo y la atención de los 5 empleados. Es funcional para un volumen bajo de reservas, pero es completamente inescalable. Intentar abrir una tercera sede o duplicar el número de reservas con este sistema llevaría al caos operativo.
    - **Pérdida de Inteligencia de Negocio:** Las preferencias de los clientes, peticiones especiales y feedback, que se encuentran "atrapados" en los chats de WhatsApp, no se almacenan de forma estructurada. Esto impide analizar patrones de consumo y anticiparse a las necesidades de los clientes para futuras visitas o para personalizar ofertas.
- **Necesidades Futuras:**
Para superar estas limitaciones y soportar su crecimiento, Alas Glamping necesita evolucionar hacia un ecosistema tecnológico que le permita:
    1. **Centralizar** toda la gestión de reservas, clientes y disponibilidad en un único sistema.
    2. **Automatizar** las tareas repetitivas como la comunicación de confirmación, recordatorios y la actualización de calendarios.
    3. **Sincronizar** la disponibilidad en tiempo real a través de todos sus canales de venta (OTAs y canal directo) para eliminar el riesgo de *overbooking*.
    4. **Gestionar** la relación con sus clientes (CRM) de forma estructurada para poder cumplir su promesa de una experiencia personalizada a mayor escala.