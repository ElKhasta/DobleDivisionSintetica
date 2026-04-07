import customtkinter as ctk
from CTkTable import CTkTable
from sympy import Poly, symbols
import re # Librería para limpieza inteligente de texto

class AppDivisionSintetica(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 1. Configuración de Apariencia (Modo Claro de Alto Contraste)
        ctk.set_appearance_mode("Light") 
        ctk.set_default_color_theme("blue")
        
        self.title("Ingeniería Numérica: Doble División Sintética Pro")
        self.geometry("1000x750")
        self.configure(fg_color="#F5F5F5") 

        # --- PANEL DE ENTRADA ---
        self.frame_top = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#CCCCCC")
        self.frame_top.pack(pady=25, padx=20, fill="x")

        self.lbl_eq = ctk.CTkLabel(self.frame_top, text="Ecuación:", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_eq.pack(side="left", padx=15, pady=20)
        
        # El placeholder ahora muestra que acepta formatos sencillos
        self.entry_eq = ctk.CTkEntry(self.frame_top, placeholder_text="ej. 3x3 - 2x + 5", width=350, text_color="black")
        self.entry_eq.pack(side="left", padx=5)

        self.lbl_r = ctk.CTkLabel(self.frame_top, text="Raíz r:", font=("Arial", 14, "bold"), text_color="black")
        self.lbl_r.pack(side="left", padx=(20, 5))

        self.entry_r = ctk.CTkEntry(self.frame_top, placeholder_text="0", width=70, text_color="black")
        self.entry_r.pack(side="left", padx=5)

        # Botones de Acción
        self.btn_calcular = ctk.CTkButton(
            self.frame_top, text="CALCULAR", 
            fg_color="#2E7D32", hover_color="#1B5E20",
            text_color="white", font=("Arial", 12, "bold"),
            command=self.ejecutar_logica
        )
        self.btn_calcular.pack(side="left", padx=15)

        self.btn_limpiar = ctk.CTkButton(
            self.frame_top, text="LIMPIAR", 
            fg_color="#D32F2F", hover_color="#B71C1C",
            text_color="white", font=("Arial", 12, "bold"),
            command=self.limpiar_campos
        )
        self.btn_limpiar.pack(side="left", padx=5)

        # --- ZONA DE VISUALIZACIÓN ---
        self.label_titulo_tabla = ctk.CTkLabel(self, text="Cascada de Cálculo (Método de Horner)", 
                                             font=("Arial", 18, "bold"), text_color="#111111")
        self.label_titulo_tabla.pack(pady=(10, 0))

        self.contenedor_tabla = ctk.CTkScrollableFrame(self, height=320, fg_color="white", 
                                                      border_width=1, border_color="#B0B0B0")
        self.contenedor_tabla.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.tabla_proceso = None

        # --- PANEL DE RESULTADOS ---
        self.frame_res = ctk.CTkFrame(self, fg_color="#E3F2FD", border_width=1, border_color="#90CAF9")
        self.frame_res.pack(pady=25, fill="x", padx=20)

        self.lbl_p_resultado = ctk.CTkLabel(self.frame_res, text="P(r) = ?", 
                                           font=("Consolas", 38, "bold"), text_color="#1B5E20")
        self.lbl_p_resultado.pack(side="left", expand=True, pady=35)

        self.lbl_dp_resultado = ctk.CTkLabel(self.frame_res, text="P'(r) = ?", 
                                            font=("Consolas", 38, "bold"), text_color="#0D47A1")
        self.lbl_dp_resultado.pack(side="left", expand=True, pady=35)

    def limpiar_texto_ecuacion(self, texto):
        """Convierte entradas humanas como '3x2' en estándares de Python '3*x**2'."""
        texto = texto.lower().replace(" ", "")
        # 1. Reemplazar ^ por **
        texto = texto.replace("^", "**")
        # 2. Insertar * entre número y x (ej. 3x -> 3*x)
        texto = re.sub(r'(\d+)x', r'\1*x', texto)
        # 3. Insertar ** para potencias pegadas (ej. x2 -> x**2)
        # Solo si no tiene ya el **
        texto = re.sub(r'x(\d+)', r'x**\1', texto)
        # 4. Corregir casos donde quedó x*** (por haber tenido ^ originalmente)
        texto = texto.replace("***", "**")
        return texto

    def ejecutar_logica(self):
        try:
            # Procesamiento de la entrada
            entrada_sucia = self.entry_eq.get()
            if not entrada_sucia: return
            
            entrada_limpia = self.limpiar_texto_ecuacion(entrada_sucia)
            
            x = symbols('x')
            poli = Poly(entrada_limpia, x)
            
            r_val = float(self.entry_r.get() if self.entry_r.get() else 0)
            coefs = [float(c) for c in poli.all_coeffs()]
            grado = len(coefs) - 1

            # --- ALGORITMO DE DOBLE DIVISIÓN ---
            # Primera pasada
            b = [0] * len(coefs)
            b[0] = coefs[0]
            for i in range(1, len(coefs)):
                b[i] = coefs[i] + b[i-1] * r_val
            
            # Segunda pasada
            c = [0] * (len(b) - 1)
            c[0] = b[0]
            for i in range(1, len(b) - 1):
                c[i] = b[i] + c[i-1] * r_val

            # Actualizar Tabla y Etiquetas
            self.mostrar_resultados(grado, coefs, b, c, r_val)

        except Exception as e:
            self.lbl_p_resultado.configure(text="Error de Entrada", text_color="#B71C1C")
            print(f"Error: {e}")

    def mostrar_resultados(self, grado, coefs, b, c, r):
        # Preparar encabezados dinámicos
        encabezados = [f"x^{grado-i}" if grado-i > 0 else "Indep." for i in range(len(coefs))]
        
        datos = [
            encabezados,
            [f"{n:g}" for n in coefs],
            [f"{n:g}" for n in b],
            [f"{n:g}" for n in c] + ["---"]
        ]

        if self.tabla_proceso:
            self.tabla_proceso.destroy()
        
        self.tabla_proceso = CTkTable(
            self.contenedor_tabla, 
            row=4, 
            column=len(coefs), 
            values=datos,
            text_color="black",
            font=("Arial", 13)
        )
        self.tabla_proceso.pack(expand=True, fill="both", pady=10)
        
        # Colores de fila para distinguir procesos
        self.tabla_proceso.edit_row(2, fg_color="#C8E6C9") # P(r) - Verde Pastel
        self.tabla_proceso.edit_row(3, fg_color="#BBDEFB") # P'(r) - Azul Pastel

        self.lbl_p_resultado.configure(text=f"P({r:g}) = {b[-1]:g}")
        self.lbl_dp_resultado.configure(text=f"P'({r:g}) = {c[-1]:g}")

    def limpiar_campos(self):
        self.entry_eq.delete(0, 'end')
        self.entry_r.delete(0, 'end')
        if self.tabla_proceso:
            self.tabla_proceso.destroy()
            self.tabla_proceso = None
        self.lbl_p_resultado.configure(text="P(r) = ?", text_color="#1B5E20")
        self.lbl_dp_resultado.configure(text="P'(r) = ?", text_color="#0D47A1")
        self.entry_eq.focus()

if __name__ == "__main__":
    app = AppDivisionSintetica()
    app.mainloop()