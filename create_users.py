import boto3
import secrets
import string
import getpass
import csv
from botocore.exceptions import ClientError
from unidecode import unidecode

# --- Configuración de Variables Fijas ---
USERS_FILE = 'users.txt'
OUTPUT_CREDENTIALS_FILE = 'credentials_users.csv'

# --- Funciones Auxiliares ---

def get_aws_account_id(session):
    """Obtiene el ID de la cuenta de AWS para construir la URL de login."""
    try:
        sts_client = session.client('sts')
        return sts_client.get_caller_identity()['Account']
    except ClientError as e:
        print(f"❌ Error fatal: No se pudo obtener el Account ID. Verifica tus credenciales y el perfil. Error: {e}")
        exit()

def generate_secure_password(length=12):
    """Genera una contraseña segura."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{};':,./<>?"
    while True:
        password = ''.join(secrets.choice(alphabet) for i in range(length))
        if (any(c.islower() for c in password)
                and any(c.isupper() for c in password)
                and any(c.isdigit() for c in password)
                and any(c in "!@#$%^&*()_+-=[]{};':,./<>?" for c in password)):
            break
    return password

# --- Lógica Principal ---

def main():
    """
    Función principal que lee, formatea, crea usuarios y exporta un reporte.
    """
    # 1. Solicitar datos de entrada por consola
    print("--- Configuración de la Automatización ---")
    aws_profile_name = input("Ingrese el nombre del perfil de AWS CLI a utilizar: ")
    iam_group_name = input("Ingrese el nombre del grupo de IAM para los usuarios: ")
    print("------------------------------------------\n")

    # 2. Inicializar sesión y cliente de IAM usando el perfil de AWS CLI
    try:
        session = boto3.Session(profile_name=aws_profile_name)
        iam_client = session.client('iam')
        # Verificamos la región configurada en el perfil
        aws_region = session.region_name
        if not aws_region:
            print("🟡 Advertencia: No se encontró una región en el perfil. Usando 'us-east-1' por defecto.")
            aws_region = 'us-east-1' # Región por defecto si no está en el perfil
        print(f"✅ Conexión con AWS IAM establecida usando el perfil '{aws_profile_name}' en la región '{aws_region}'.")
    except ClientError as e:
        print(f"❌ Error de credenciales: {e}. Asegúrate de que el perfil '{aws_profile_name}' es correcto.")
        return
    except Exception as e:
        print(f"❌ Error al inicializar la sesión de Boto3: {e}")
        return

    # 3. Obtener el ID de la cuenta y construir la URL base
    aws_account_id = get_aws_account_id(session)
    console_url = f"https://{aws_account_id}.signin.aws.amazon.com/console"
    print(f"➡️ URL de acceso a la consola: {console_url}")

    # 4. Leer el archivo de texto
    try:
        with open(USERS_FILE, 'r', encoding='latin-1') as f:
            student_names = f.readlines()
        print(f"✅ Se encontraron {len(student_names)} nombres en el archivo.")
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo '{USERS_FILE}'.")
        return
    
    # 5. Procesar estudiantes y crear usuarios
    results = []
    for full_name in student_names:
        # Limpiamos espacios y comillas dobles
        formatted_name = full_name.strip().replace('"', '').title()
        
        if not formatted_name:
            continue

        parts = formatted_name.lower().split()
        if len(parts) >= 2:
            username = f"{parts[0]}.{parts[-1]}"
        elif len(parts) == 1:
            username = parts[0]
        else:
            continue
        
        # Transforma ñ a n y elimina tildes
        username = unidecode(username)
        
        print(f"\n🔄 Procesando: '{formatted_name}'  (Usuario: {username})")

        try:
            iam_client.create_user(UserName=username)
            print(f"  -> Usuario '{username}' creado.")
            
            password = generate_secure_password()
            iam_client.create_login_profile(
                UserName=username,
                Password=password,
                PasswordResetRequired=True
            )
            print(f"  -> Perfil de login creado.")
            
            iam_client.add_user_to_group(GroupName=iam_group_name, UserName=username)
            print(f"  -> Usuario '{username}' agregado al grupo '{iam_group_name}'.")

            results.append({
                'NombreCompleto': formatted_name,
                'UsuarioIAM': username,
                'ContrasenaInicial': password,
                'URLdeAcceso': console_url
            })

        except ClientError as e:
            if e.response['Error']['Code'] == 'EntityAlreadyExists':
                print(f"  -> 🟡 Advertencia: El usuario '{username}' ya existe. Se omite.")
            else:
                print(f"  -> ❌ ERROR para '{username}': {e}")

    # 6. Exportar los resultados a un archivo CSV
    if results:
        try:
            with open(OUTPUT_CREDENTIALS_FILE, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['NombreCompleto', 'UsuarioIAM', 'ContrasenaInicial', 'URLdeAcceso']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
                
                writer.writeheader()
                writer.writerows(results)
            print(f"\n🎉 ¡Proceso completado! Se ha generado el archivo '{OUTPUT_CREDENTIALS_FILE}'.")
        except Exception as e:
            print(f"❌ Error al escribir el archivo CSV: {e}")
    else:
        print("\nNo se procesaron nuevos usuarios.")

if __name__ == "__main__":
    main()