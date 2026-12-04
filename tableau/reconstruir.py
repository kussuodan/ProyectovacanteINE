"""Genera el libro de Tableau con los cinco CSV situados en ../data."""
import copy
import csv
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
VERSION = "10.4"
NS = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", NS)
# (Tipo físico, título en el libro). Los nombres internos coinciden con los CSV.
FIELDS = {
    "anio": ("integer", "Año"), "entidad": ("string", "Entidad"),
    "distrito_demo": ("string", "Distrito simulado"),
    "lista_nominal": ("integer", "Lista nominal"), "votos_emitidos": ("integer", "Votos emitidos"),
    "casillas_aprobadas": ("integer", "Casillas aprobadas"), "casillas_instaladas": ("integer", "Casillas instaladas"),
    "mes": ("date", "Mes"), "modalidad": ("string", "Modalidad"),
    "convocados": ("integer", "Personas convocadas"), "asistentes": ("integer", "Asistencias"),
    "acreditados": ("integer", "Acreditaciones"), "fecha": ("date", "Fecha"), "estacion": ("string", "Estación"),
    "producto": ("string", "Producto"), "litros_reales": ("real", "Litros observados"),
    "pronostico_7d": ("real", "Pronóstico a siete días (L)"), "error_absoluto": ("real", "Error absoluto (L)"),
    "ingresos_mxn": ("real", "Ventas (MXN)"),
    "periodo": ("string", "Período del pronóstico"), "credito_id": ("string", "Crédito"),
    "fecha_corte": ("date", "Fecha de corte"), "segmento": ("string", "Segmento"),
    "saldo_pendiente": ("real", "Saldo pendiente (MXN)"), "dias_mora": ("integer", "Días de mora"),
    "saldo_30": ("real", "Saldo con mora de 30 días o más (MXN)"),
    "fuente": ("string", "Fuente"), "regla": ("string", "Regla de control"),
    "evaluados": ("integer", "Pruebas ejecutadas"), "incidencias": ("integer", "Pruebas con incidencia"),
}
# Fuente, título, descripción, filtro compartido, campos del indicador, hojas.
CASES = {
  "electoral": (
    "Inteligencia electoral",
    "Participación y despliegue de casillas en distritos simulados.",
    "entidad", "Participación", "votos_emitidos", "lista_nominal",
    [
      ("Participación acumulada", "Tasa", None, "KPI"),
      ("Votos emitidos", "votos_emitidos", None, "KPI"),
      ("Participación por entidad", "Tasa", "entidad", "Bar"),
      ("Instalación por año", "Instalacion", "anio", "Bar"),
    ],
  ),
  "capacitacion": (
    "Capacitación institucional",
    "Cobertura de acreditación sobre la convocatoria y evolución mensual.",
    "entidad", "Cobertura de acreditación", "acreditados", "convocados",
    [
      ("Cobertura de acreditación", "Tasa", None, "KPI"),
      ("Personas convocadas", "convocados", None, "KPI"),
      ("Acreditación por modalidad", "Tasa", "modalidad", "Bar"),
      ("Evolución de la cobertura", "Tasa", "mes", "Line"),
    ],
  ),
  "combustible": (
    "Demanda de combustible",
    "Error histórico a siete días y pronóstico de la semana siguiente. El WAPE utiliza días con ventas observadas.",
    "estacion", "WAPE", "error_absoluto", "litros_reales",
    [
      ("Error ponderado (WAPE)", "Tasa", None, "KPI"),
      ("Volumen observado (L)", "litros_reales", None, "KPI"),
      ("Error por producto", "Tasa", "producto", "Bar"),
      ("Volumen observado por día (L)", "litros_reales", "fecha", "Line"),
      ("Pronóstico próximo por día (L)", "Futuro", "fecha", "Line"),
    ],
  ),
  "cartera": (
    "Riesgo de cartera",
    "Saldo pendiente y exposición a créditos que acumulan al menos treinta días de mora.",
    "entidad", "Proporción de saldo en mora", "saldo_30", "saldo_pendiente",
    [
      ("Exposición con mora de 30 días", "Tasa", None, "KPI"),
      ("Saldo pendiente (MXN)", "saldo_pendiente", None, "KPI"),
      ("Exposición por segmento", "Tasa", "segmento", "Bar"),
      ("Saldo en mora por entidad (MXN)", "saldo_30", "entidad", "Bar"),
    ],
  ),
  "auditoria": (
    "Calidad de datos",
    "Incidencias por control sobre copias intervenidas. Una fila puede pasar por varias pruebas.",
    "fuente", "Tasa de incidencias", "incidencias", "evaluados",
    [
      ("Tasa de incidencias", "Tasa", None, "KPI"),
      ("Pruebas ejecutadas", "evaluados", None, "KPI"),
      ("Incidencias por fuente", "incidencias", "fuente", "Bar"),
      ("Tasa por regla", "Tasa", "regla", "Bar"),
    ],
  ),
}

def add(parent, tag, attributes=None, content=None, **kwargs):
    attributes = dict(attributes or {}, **kwargs)
    node = ET.SubElement(parent, tag, {k: str(v) for k, v in attributes.items()})
    if content is not None:
        node.text = str(content)
    return node


def column(field, dtype, caption, formula=None):
    dimension = dtype in ("string", "date") or field == "anio"
    typ = "ordinal" if dtype == "date" else "nominal" if dimension else "quantitative"
    obj = ET.Element("column", caption=caption, datatype=dtype, name=f"[{field}]",
                     role="dimension" if dimension else "measure", type=typ)
    if formula:
        obj.set("default-format", "p0.0%")
        add(obj, "calculation", {"class": "tableau", "formula": formula})
    elif not dimension:
        obj.set("default-format", "n#,##0")
    return obj


def ratio(numerator, denominator):
    return f"IF SUM([{denominator}]) > 0 THEN SUM([{numerator}]) / SUM([{denominator}]) END"


def packaged_csv(key):
    data = (DATA / f"{key}.csv").read_bytes()
    if key != "combustible":
        return data
    history = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    with (DATA / "pronostico_siguiente.csv").open(encoding="utf-8-sig", newline="") as stream:
        future = list(csv.DictReader(stream))
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=[*history.fieldnames, "periodo"])
    writer.writeheader()
    writer.writerows(dict(row, periodo="Evaluado") for row in history)
    writer.writerows(dict(row, periodo="Proyección") for row in future)
    return out.getvalue().encode("utf-8")


def source(parent, key, spec):
    name = "federated." + key
    caption, _, _, rate_caption, numerator, denominator, _ = spec
    ds = add(parent, "datasource", caption=caption, inline="true", name=name, version=VERSION)
    con = add(ds, "connection", {"class": "federated"})
    nc = add(add(con, "named-connections"), "named-connection", caption=caption, name="textscan." + key)
    filename = key + ".csv"
    add(nc, "connection", {"class": "textscan", "directory": "Data/Datasources", "filename": filename, "password": "", "server": ""})
    relation = add(con, "relation", connection=nc.get("name"), name=filename, table=f"[{key}#csv]", type="table")
    cols = add(relation, "columns", {"character-set": "UTF-8", "header": "yes", "locale": "en_US", "separator": ",", "text-qualifier": '"'})
    meta = add(con, "metadata-records")
    headers = next(csv.reader(io.StringIO(packaged_csv(key).decode("utf-8-sig"))))
    mapping = {}
    add(ds, "aliases", enabled="yes")
    for pos, field in enumerate(headers):
        dtype, label = FIELDS[field]
        simple = add(cols, "column", datatype=dtype, name=field, ordinal=pos)
        if dtype == "date":
            simple.set("date-parse-format", "yyyy-MM-dd")
        rec = add(meta, "metadata-record", {"class": "column"})
        for attr, value in (
            ("remote-name", field), ("remote-type", {"date":7, "string":129, "real":5, "integer":20}[dtype]),
            ("local-name", f"[{field}]"), ("parent-name", f"[{filename}]"), ("remote-alias", field),
            ("ordinal", pos), ("local-type", dtype), ("aggregation", {"date":"Year","string":"Count"}.get(dtype,"Sum")),
            ("contains-null","true")
        ):
            add(rec, attr, content=value)
        mapping[field] = column(field, dtype, label)
    mapping["Tasa"] = column("Tasa", "real", rate_caption, ratio(numerator, denominator))
    if key == "electoral":
        mapping["Instalacion"] = column("Instalacion", "real", "Casillas instaladas / aprobadas",
                                       ratio("casillas_instaladas", "casillas_aprobadas"))
    if key == "combustible":
        mapping["Futuro"] = column("Futuro", "real", "Proyección (L)")
        add(mapping["Futuro"], "calculation", {"class":"tableau", "formula":'IF [periodo] = "Proyección" THEN [pronostico_7d] END'})
    ds.extend(mapping.values())
    return name, mapping


def instance(field, mapping, marks):
    if field in ("Tasa", "Instalacion"):
        prefix, deriv, typ, suffix = "usr", "User", "quantitative", "qk"
    elif mapping[field].get("datatype") == "date" and marks == "Line":
        prefix, deriv = ("tmn", "Month-Trunc") if field == "mes" else ("tdy", "Day-Trunc")
        typ, suffix = "quantitative", "qk"
    elif mapping[field].get("role") == "dimension":
        prefix, deriv, typ, suffix = "none", "None", "nominal", "nk"
    else:
        prefix, deriv, typ, suffix = "sum", "Sum", "quantitative", "qk"
    return ET.Element("column-instance", column=f"[{field}]", derivation=deriv,
                      name=f"[{prefix}:{field}:{suffix}]", pivot="key", type=typ)


def worksheet(parent, name, ds_title, mapping, spec, filter_field, group_id):
    title, metric, dimension, kind = spec
    ws = add(parent,"worksheet",name=title)
    run = add(add(add(add(ws,"layout-options"),"title"),"formatted-text"),"run",
              bold="true",fontsize="13",fontcolor="#143B42")
    run.text = title
    table = add(ws,"table")
    view = add(table,"view")
    add(add(view,"datasources"),"datasource",caption=ds_title,name=name)
    deps = add(view,"datasource-dependencies",datasource=name)
    active = list(dict.fromkeys(f for f in (dimension, metric, filter_field) if f))
    needed = set(active)
    for f in active:
        calc = mapping[f].find("calculation")
        if calc is not None:
            needed.update(re.findall(r"\[([^\]]+)\]", calc.get("formula")))
    for f in mapping:
        if f in needed:
            deps.append(copy.deepcopy(mapping[f]))
    if metric == "Futuro" or metric == "litros_reales" and kind == "Line":
        active.append("periodo")
        if "periodo" not in needed:
            deps.append(copy.deepcopy(mapping["periodo"]))
    instances = {f:instance(f, mapping, kind) for f in active}
    deps.extend(instances.values())
    def fieldref(f):
        return f"[{name}].{instances[f].get('name')}"
    filtr = add(view,"filter",{"class":"categorical","column":fieldref(filter_field),"filter-group":group_id})
    add(filtr,"groupfilter",{"function":"level-members", "level":instances[filter_field].get("name"),
                             f"{{{NS}}}ui-enumeration":"all",f"{{{NS}}}ui-marker":"enumerate"})
    period = "Proyección" if metric == "Futuro" else "Evaluado" if metric == "litros_reales" and kind == "Line" else None
    if period:
        scope = add(view,"filter",{"class":"categorical","column":fieldref("periodo")})
        add(scope,"groupfilter",{"function":"member","level":instances["periodo"].get("name"),
                                 "member":f'"{period}"',f"{{{NS}}}ui-domain":"database",
                                 f"{{{NS}}}ui-enumeration":"inclusive",f"{{{NS}}}ui-marker":"enumerate"})
    slices = add(view,"slices")
    add(slices,"column",content=fieldref(filter_field))
    if period:
        add(slices,"column",content=fieldref("periodo"))
    add(view,"aggregation",value="true")
    add(table,"style")
    pane = add(add(table,"panes"),"pane",{"selection-relaxation-option":"selection-relaxation-allow"})
    add(add(pane,"view"),"breakdown",value="auto")
    add(pane,"mark",{"class": "Text" if kind=="KPI" else kind})
    if kind=="KPI":
        add(add(pane,"encodings"),"text",column=fieldref(metric))
    pane_style = add(pane,"style")
    mark_rule = add(pane_style,"style-rule",element="mark")
    add(mark_rule,"format",attr="mark-color",value="#956923" if metric=="Futuro" else "#08796E")
    if kind=="KPI":
        label = add(pane_style,"style-rule",element="label")
        add(label,"format",attr="font-size",value="26")
        add(label,"format",attr="font-weight",value="bold")
        add(label,"format",attr="font-color",value="#143B42")
    add(table,"rows",content=fieldref(dimension) if kind=="Bar" else fieldref(metric) if kind=="Line" else None)
    add(table,"cols",content=fieldref(metric) if kind=="Bar" else fieldref(dimension) if kind=="Line" else None)
    return fieldref(filter_field)


def dashboard(parent, title, description, sheets, filter_ref):
    dash = add(parent,"dashboard",name=title)
    add(dash,"style")
    add(dash,"size",maxheight="700",minheight="700",maxwidth="1120",minwidth="1120",**{"sizing-mode":"fixed"})
    zones = add(dash,"zones",**{"use-insets":"false"})
    def zone(i,xywh,**attributes):
        x,y,w,h=xywh
        return add(zones,"zone",id=i,x=x,y=y,w=w,h=h,**attributes)
    def text_zone(i,xywh,txt,size,color,bold=False):
        z=zone(i,xywh,type="text")
        add(add(z,"formatted-text"),"run",content=txt,fontsize=size,fontcolor=color,bold=str(bold).lower())
    text_zone(1,(2800,2400,70000,6500),title,"21","#143B42",True)
    text_zone(2,(2800,9950,71400,7000),description,"11","#48656A")
    zone(3,(76500,3300,20800,11500),type="filter",mode="checkdropdown",name=sheets[0][0],param=filter_ref,values="database")
    area=[(3000,20500,45000,17500),(52000,20500,45000,17500),
          (3000,42500,45200,47400),(52000,42500,45200,47400)]
    if len(sheets)==5:
        area[2:] = [(3000,42500,37400,47400),(43800,42500,53100,22500),(43800,66800,53100,23100)]
    for i,(sheet,coords) in enumerate(zip(sheets,area),4):
        zone(i,coords,name=sheet[0],**{"show-title":"true"})
    text_zone(12,(3000,93700,94000,5400),
              "Héctor Daniel Flores López   ·   Portafolio de análisis de datos   /   Datos simulados","10","#48656A")
    return dash


def build():
    wb=ET.Element("workbook", {"original-version":VERSION,"version":VERSION,"source-platform":"win"})
    sources=add(wb,"datasources")
    sheets=add(wb,"worksheets")
    dashboards=add(wb,"dashboards")
    windows=add(wb,"windows",**{"source-height":"30"})
    for i,(key,spec) in enumerate(CASES.items(),1):
        ds, mapping = source(sources,key,spec)
        title,description,filter_field,_,_,_,charts=spec
        for chart in charts:
            ref = worksheet(sheets, ds,title,mapping,chart,filter_field,i)
            win=add(windows,"window",{"class":"worksheet","hidden":"true","name":chart[0]})
            add(add(win,"viewpoint"),"zoom",type="entire-view")
        dashboard(dashboards,title,description,charts,ref)
        win=add(windows,"window",{"class":"dashboard","name":title})
        if i==1:
            win.set("maximized","true")
        viewpoints=add(win,"viewpoints")
        for chart in charts:
            add(add(viewpoints,"viewpoint",name=chart[0]),"zoom",type="fit-width" if chart[2]=="entidad" else "entire-view")
    ET.indent(wb)
    name="Portafolio_Daniel_Flores"
    output=HERE/(name+".twbx")
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(name+".twb",ET.tostring(wb,encoding="utf-8",xml_declaration=True))
        for key in CASES:
            z.writestr(f"Data/Datasources/{key}.csv", packaged_csv(key))
    verify(output)
    print(f"Libro verificado: {output.name}.")

def verify(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        wb=ET.fromstring(z.read(path.stem+".twb"))
        ws={s.get("name"):s for s in wb.findall("worksheets/worksheet")}
        db=wb.findall("dashboards/dashboard")
        assert len(db)==5 and len(ws)==sum(len(spec[-1]) for spec in CASES.values())
        for ds in wb.findall("datasources/datasource"):
            con=ds.find(".//named-connection/connection")
            rel=ds.find(".//relation/columns")
            filename=con.get("filename")
            bundled=z.read(con.get("directory")+"/"+filename)
            assert bundled==packaged_csv(Path(filename).stem)
            assert [col.get("name") for col in rel]==next(csv.reader(bundled.decode("utf-8-sig").splitlines()))
        for dash in db:
            sheets=[s for s in dash.findall("zones/zone") if s.get("type") is None]
            control=dash.find("zones/zone[@type='filter']")
            assert len(sheets)>=4 and control.get("name") in ws
            filter_id=None
            for zone in sheets:
                sheet=ws[zone.get("name")]
                deps=sheet.find(".//datasource-dependencies")
                declared={c.get("name") for c in deps.findall("column")}
                refs=set()
                for inst in deps.findall("column-instance"):
                    assert inst.get("column") in declared
                    refs.add(f"[{deps.get('datasource')}].{inst.get('name')}")
                for field in sheet.findall(".//table/rows")+sheet.findall(".//table/cols"):
                    assert not field.text or field.text in refs
                for field in sheet.findall(".//encodings/text"):
                    assert field.get("column") in refs
                f=sheet.find(".//filter")
                assert f.get("column")==control.get("param") and f.get("column") in refs
                if filter_id is None:
                    filter_id=f.get("filter-group")
                assert f.get("filter-group")==filter_id
if __name__=="__main__":
    build()
