# Script de Creación Masiva de Usuarios en AWS IAM

Este script de Python automatiza el proceso de creación y configuración de múltiples usuarios de AWS IAM. Está diseñado para administradores de academias, instructores de capacitación o cualquier persona que necesite aprovisionar rápidamente cuentas de estudiantes en un entorno de AWS.

El script lee un listado de nombres desde un archivo de texto (`users.txt`), crea un usuario IAM para cada uno, genera una contraseña segura, lo asigna a un grupo específico y finalmente exporta un archivo CSV (`credentials_users.csv`) con las credenciales de acceso.

---

## 🚀 Características Principales

* **Creación Masiva:** Procesa el archivo `users.txt` con un listado de nombres para crear múltiples usuarios de una sola vez.
* **Formateo Inteligente:**
    * Crea nombres de usuario estandarizados en formato `nombre.apellido`.
    * Limpia los nombres de entrada, eliminando caracteres problemáticos como comillas (`"`).
    * Convierte caracteres especiales (como `ñ` a `n`) y elimina tildes para asegurar la compatibilidad con IAM.
* **Seguridad Primero:**
    * **Sin Credenciales Expuestas:** No almacena *ninguna* clave de acceso en el código. Utiliza los perfiles de la AWS CLI.
    * **Contraseñas Seguras:** Genera una contraseña aleatoria y robusta para cada usuario.
    * **Reseteo Obligatorio:** Fuerza a que el usuario cambie su contraseña en el primer inicio de sesión.
* **Reporte de Salida:** Genera un archivo `credentials_users.csv` con el nombre completo, el usuario de IAM, la contraseña inicial y la URL de acceso a la consola, listo para ser distribuido de forma segura a los usuarios.

---

## 🛠️ Requisitos Previos

Antes de ejecutar el script, asegúrate de tener lo siguiente:

1.  **Python 3.12** instalado.
2.  **AWS CLI** instalado.
3.  **Un perfil de AWS CLI configurado** con credenciales que tengan permisos de IAM (específicamente `iam:CreateUser`, `iam:CreateLoginProfile`, `iam:AddUserToGroup` y `sts:GetCallerIdentity`).

    ```bash
    # Si aún no lo has hecho, configura tu perfil:
    aws configure --profile nombre-del-perfil
    ```

---

## ⚙️ Instalación

1.  Clona este repositorio o descarga el script (`create_users.py`).
2.  (Opcional pero recomendado) Crea y activa un entorno virtual:
    ```bash
    python -m venv venv
    # En Windows
    .\venv\Scripts\activate
    # En macOS/Linux
    source venv/bin/activate
    ```
3.  Instala las dependencias necesarias. Crea un archivo `requirements.txt` en la misma carpeta:

    **requirements.txt**
    ```
    boto3
    unidecode
    ```
    Luego, instálalas con:
    ```bash
    pip install -r requirements.txt
    ```

---

## 🏁 Modo de Uso

1.  **Prepara el archivo de usuarios:** Crea un archivo llamado **`users.txt`** en la misma carpeta que el script. Añade el nombre completo de cada usuario, **uno por línea**.

    **Ejemplo de `users.txt`:**
    ```
    Milo Gallego
    Jon Snow
    Erick Cartman
    Test Castañeda
    ```

2.  **Ejecuta el script** desde tu terminal:
    ```bash
    python create_users.py
    ```

3.  **Ingresa los datos** que te solicita el script:
    * `Ingrese el nombre del perfil de AWS CLI a utilizar:` (Ej: `nombre-del-perfil`)
    * `Ingrese el nombre del grupo de IAM para los usuarios:` (Ej: `Pruebas`)

4.  **Revisa la salida:** El script procesará la lista y creará los usuarios. Al finalizar, encontrarás un nuevo archivo llamado **`credentials_users.csv`** con toda la información de acceso.

    **Ejemplo de `credentials_users.csv`:**
    ```csv
    NombreCompleto;UsuarioIAM;ContrasenaInicial;URLdeAcceso
    Milo Gallego;milo.gallego;!p@ssW0rd_123;[https://123456789012.signin.aws.amazon.com/console](https://123456789012.signin.aws.amazon.com/console)
    Jon Snow;jon.snow;s3cUr3_p@ss!;[https://123456789012.signin.aws.amazon.com/console](https://123456789012.signin.aws.amazon.com/console)
    ```

---

## 🔒 ¡ADVERTENCIA DE SEGURIDAD!

El código de este script (`.py`) es seguro para ser público, ya que no contiene credenciales.

Sin embargo, los archivos de entrada y salida **son extremadamente sensibles**.

* `users.txt`: Contiene información personal (PII) de tus usuarios.
* `credentials_users.csv`: **¡Contiene las contraseñas de tus usuarios!**

**NUNCA** subas estos archivos a un repositorio de Git. Para prevenir accidentes, asegúrate de que tu archivo `.gitignore` contenga lo siguiente:

```.gitignore
# Archivos de credenciales y datos sensibles
*.csv
*.txt

# Excluir el archivo de requisitos para que SÍ se suba
!requirements.txt

# Entornos virtuales
venv/
.venv/

# Archivos de caché de Python
__pycache__/
*.pyc