import csv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import oracledb

# oracledb.init_oracle_client()
# conn = oracledb.connect(user='EPIC2024', password='LOCAL', dsn='120.138.9.15/ORCLSTAND')
# cur = conn.cursor()

oracledb.init_oracle_client()
conn = oracledb.connect(user="EPIC2024", password="EPIC$8179", dsn="172.18.6.94:1522/ORCL")
cur = conn.cursor()


driver = webdriver.Chrome()
driver.maximize_window()

login_url = "https://ceoaperolls.ap.gov.in/Excel_datainto_Table/Monthly_Pooling_App"
 
driver.get(login_url)

Select_District = Select(driver.find_element(By.XPATH, "/html/body/div[3]/div/div/div[2]/div/form/div[5]/div[2]/select"))
Select_District.select_by_value("18")

Select_AC = Select(driver.find_element(By.XPATH, "/html/body/div[3]/div/div/div[2]/div/form/div[5]/div[4]/select"))
Select_AC.select_by_value("117")
V_SNO = 1
Part_No = 1
try:
    while Part_No <= 248:
        Select_Part_No = Select(driver.find_element(By.XPATH, "/html/body/div[3]/div/div/div[2]/div/form/div[5]/div[6]/select"))
        Select_Part_No.select_by_value(str(Part_No))

        Form_Type = 1
        while Form_Type <= 3:
            try:
                Select_Form_Type = Select(driver.find_element(By.XPATH, "//html/body/div[3]/div/div/div[2]/div/form/div[6]/div[2]/select"))
                Select_Form_Type.select_by_value(str(Form_Type))
                if Form_Type == 1:
                    v_form_status = 'A'
                elif Form_Type == 2:
                    v_form_status = 'M'
                elif Form_Type == 3:
                    v_form_status = 'D'

                Select_Month = Select(driver.find_element(By.XPATH, "/html/body/div[3]/div/div/div[2]/div/form/div[6]/div[4]/select"))
                Select_Month.select_by_value("4")

                # WebDriverWait(driver, 2).until(EC.presence_of_element_located((By.XPATH, '/html/body/div[3]/div/div/div[2]/div/form/div[6]/div[5]/input')))
                Get_data_button = driver.find_element(By.XPATH, "/html/body/div[3]/div/div/div[2]/div/form/div[6]/div[5]/input")
                Get_data_button.click()

                rows = driver.find_elements(By.XPATH,'/html/body/div[3]/div/div/div[2]/div/form/div[9]/div/div/div/table/tbody/tr')
                
                index = 1
                for row in rows:
                    index += 1
                
                    PART_no_val = row.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/form/div[9]/div/div/div/table/tbody/tr['+str(index)+']/td[1]').text
                    PS_Name_val = row.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/form/div[9]/div/div/div/table/tbody/tr['+str(index)+']/td[2]').text
                    EPIC_no_val = row.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/form/div[9]/div/div/div/table/tbody/tr['+str(index)+']/td[3]').text
                    Name_val = row.find_element(By.XPATH, '/html/body/div[3]/div/div/div[2]/div/form/div[9]/div/div/div/table/tbody/tr['+str(index)+']/td[4]').text

                    Chk_EpicExists = "SELECT COUNT(1) AS CNT_EXISTS FROM EC_ADD_MOD_DEL_DATA WHERE EPICNO = '" + EPIC_no_val + "' \
                                            AND FORM_TYPE = '"+v_form_status+"'"
                    cur.execute(Chk_EpicExists) # Execute an statement
                    res_exists = cur.fetchall()
                    
                    for rw in res_exists:
                        v_formexist = rw[0]  

                        if (v_formexist == 0):
                            del_epic = "DELETE FROM EC_ADD_MOD_DEL_DATA WHERE EPICNO = '"+ EPIC_no_val +"' "                    
                            cur.execute(del_epic) # Execute an statement
                            conn.commit()

                            insert_data = \
                                        "INSERT INTO EC_ADD_MOD_DEL_DATA (SNO, PART_NO, PS_NAME, EPICNO, NAME, FORM_TYPE, MONTH_YEAR) \
                                        VALUES ('"+ str(V_SNO) +"', '"+ PART_no_val +"', '"+ PS_Name_val +"','"+ EPIC_no_val +"', '"+ Name_val +"', '"+ v_form_status +"', 'APL24')"
                                        
                            cur.execute(insert_data) # Execute an INSERT statement
                            conn.commit() # Commit the changes to the database
                        else:
                            del_epic = "DELETE FROM EC_ADD_MOD_DEL_DATA WHERE EPICNO = '"+ EPIC_no_val +"' "                    
                            cur.execute(del_epic) # Execute an statement
                            conn.commit()

                            insert_data = \
                                        "INSERT INTO EC_ADD_MOD_DEL_DATA (SNO, PART_NO, PS_NAME, EPICNO, NAME, FORM_TYPE) \
                                        VALUES ('"+ str(V_SNO) +"', '"+ PART_no_val +"', '"+ PS_Name_val +"','"+ EPIC_no_val +"', '"+ Name_val +"', '"+ v_form_status +"', 'APL24')"
                                        
                            cur.execute(insert_data) # Execute an INSERT statement
                            conn.commit() # Commit the changes to the database
                        V_SNO += 1

            except:
                pass
            Form_Type += 1
        Part_No += 1
except:
    pass
driver.quit()
cur.close()
conn.close()
