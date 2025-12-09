import getpass
import os

from netmiko import ConnectHandler
from netmiko import NetmikoTimeoutException
from netmiko import NetmikoAuthenticationException

from paramiko import ssh_exception

### DEBUT DE ZONE DE MODIFICATION DES VARIABLES ###

# Inventaire des hosts
fic_db = "hpe_db"

### FIN DE ZONE DE MODIFICATION DES VARIABLES ###

# Verification de l'existence des fichiers
if os.path.isfile(fic_db) != 1:
    print("\n######## ERREUR #######\n\nLe fichier inventaire des hosts "+fic_db+" n'existe pas.")
    input("\nEntree pour quitter le programme")
    quit()

print("#######################################")
print("#                                     #")
print("#                 HPE                 #")
print("#      Check @MAC / interface         #")
print("#                                     #")
print("#######################################")


user = input("Login : ")
passwd = getpass.getpass("Password : ")

rt_list = open(fic_db, 'r')

lignes=rt_list.readlines() #lecture de toutes les lignes du fichier
rt_list.close()

#Creation du fichier de log
fic_log = open("mac_verif.log", "w")


#Fichier dans lequel est écrit les interfaces UP du switch avant traitement
#tampon = open("tampon.txt", "w")

for line in lignes:
	try:
		router = line
		connect = ConnectHandler(device_type="hp_comware", ip=router, username=user, password=passwd)
		
	except NetmikoTimeoutException:
		print(router+" injoignable")
		
	except NetmikoAuthenticationException:
		print("Authentification failed "+router)
		
	except ssh_exception:
		print("SSH erreur "+router)
		
	else:
		try:	
			print("Connexion " +router[:len(router)-1] + " : OK")
			res = connect.send_command("dis int brief | include UP | exclude InLoop | exclude NULL | exclude Vlan")
		except:
			print("Echec du passage des commandes")
			connect.disconnect()
		else:
			tampon = open("tampon.txt", "w")
			tampon.write(res)
			tampon.close()

			fic_dest = open("tampon.txt", 'r')		
			interfaces=fic_dest.readlines()
			for tmp2 in interfaces:
				res = connect.send_command("dis mac-address interface "+tmp2[:10]+" count")
				if res[:2] != 1:
					print(router[:len(router)-1]+" - interface "+tmp2[:10]+" : "+res[:2]+" @MAC")
				#else:
				#	print("Valeur = 1")
			fic_dest.close()

			#Ecriture dans le fichier de log
			fic_log.write(router[:len(router)-1]+" - interface "+tmp2[:10]+" : "+res[:2]+" @MAC")

		connect.disconnect()
fic_log.close()
rt_list.close()
print("\n\n### Fin du script ###")
