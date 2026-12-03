import pandas as pd
import streamlit as st
import plotly.express as px

################################
# CARGA DE LOS DATOS
ruta = 'tsgc-irwm.csv'
df = pd.read_csv(ruta)

################################
##### CALCULOS

num_registros = df['nombre_v_a_decreto_no_0216'].nunique()
long_total = df['longitud_km'].sum()

# CALCULO DE LONGITUD DE VIAS POR SUBREGION
km_subregion = df.groupby('sub_region')['longitud_km'].sum().reset_index()
km_subregion = km_subregion.sort_values('longitud_km', ascending=True)

# CÁLCULO DEL TOP 5 DE LAS VÍAS
top5_vias = df.sort_values('longitud_km', ascending=False).head(5)
top5_vias = top5_vias.sort_values('longitud_km', ascending=True)


################################
# VISUALIZACION


st.set_page_config(page_title='Infraestructura vial', layout='wide')

st.image('encabezado.png', width='stretch')
#st.title('Infraestructura vial del Valle del Cauca')
st.caption('Fuente: inventario publicado en Datos Abiertos Colombia.')

col1, col2 = st.columns(2)
with col1:
    st.metric('Vias Registradas', f'{num_registros} Vias')
with col2:
    st.metric('Longitud Vias Registradas', f'{long_total:.2f} Km.')


col3, col4 = st.columns(2)
with col3:
    fig_subregion = px.bar(
        top5_vias,
        x='longitud_km',
        y='sub_region',
        title='Kilómetros registrados por subregión',
        labels={'longitud_km': 'Longitud (km)', 'sub_region': 'Subregión'}
    )
    st.plotly_chart(fig_subregion, width='stretch')
with col4:
    fig_vias = px.bar(
        top5_vias,
        x='longitud_km',
        y='municipios',
        title='Las 5 vías más largas',
        labels={'longitud_km': 'Longitud (km)', 'municipios': 'Nombre de vía'},
    )
    st.plotly_chart(fig_vias, width='stretch')

  # EXPLORACIÓN DEL INVENTARIO
st.subheader('Explorar el inventario')
tab1, tab2 = st.tabs(['Consultar vías', 'Características de la red'])

with tab1:
    categorias = df['categor_a'].sort_values().unique().tolist()
    categoria = st.selectbox('Categoría de vía', ['Todas'] + categorias)

    vias = df
    if categoria != 'Todas':
        vias = vias[vias['categor_a'] == categoria]

    tabla_vias = vias[['nombre_v_a_decreto_no_0216', 'municipios', 'categor_a', 'longitud_km']]
    tabla_vias = tabla_vias.sort_values('longitud_km', ascending=False).round(2)
    tabla_vias.columns = ['Vía', 'Municipios registrados', 'Categoría', 'Longitud (km)']
    st.dataframe(tabla_vias, hide_index=True)

with tab2:
    tema = st.selectbox('¿Qué quieres comparar?', ['Superficie', 'Relieve del terreno', 'Estado'])

    if tema == 'Superficie':
        tipos = {
            'destapado': 'Destapado',
            'afirmado': 'Afirmado',
            'pavimento_asfaltico': 'Pavimento asfáltico',
            'tratamiento_superficial': 'Tratamiento superficial',
            'pavimento_r_gido': 'Pavimento rígido',
            'placa_huella': 'Placa huella',
            'pavimento_articulado': 'Pavimento articulado',
            'otro': 'Otro'
        }
    elif tema == 'Estado':
        tipos = {
            'bueno': 'Bueno', 'regular': 'Regular', 'malo': 'Malo',
            'p_simo': 'Pésimo', 'intransitable': 'Intransitable'
        }
    else:
        tipos = {
            'escarpado': 'Escarpado', 'monta_oso': 'Montañoso',
            'ondulado': 'Ondulado', 'plano': 'Plano'
        }

    # Las columnas de características están en metros. Las pasamos a km.
    km_por_tipo = df[list(tipos)].sum() / 1000
    resumen = km_por_tipo.rename(index=tipos).sort_values(ascending=True).reset_index()
    resumen.columns = [tema, 'Longitud (km)']
    fig_caracteristicas = px.bar(
        resumen,
        x='Longitud (km)',
        y=tema,
        title=f'Kilómetros por {tema.lower()} en el inventario'
    )
    st.plotly_chart(fig_caracteristicas, width='stretch')


