#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
"""Generate the simplified J1/J2 STEP preview (requires cadquery-ocp)."""
from pathlib import Path
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.gp import gp_Pnt
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone

OUTPUT = Path(__file__).resolve().parents[1]/'DigiBox.3dshapes/JST_VH_B3P-VH_1x03_P3.96mm_Vertical.step'


def generate(output=OUTPUT):
    def box(lo,hi):
        return BRepPrimAPI_MakeBox(gp_Pnt(*lo),*(b-a for a,b in zip(lo,hi))).Shape()

    # Model Y = -PCB footprint Y; Z=0 is the top board surface. Units: mm.
    housing = box((-1.95,-4.8,0),(9.87,2,2))
    for lo,hi in [((-.75,2,0),(8.67,3.7,10.9)),((-.75,.8,9.6),(8.67,2,10.9))]:
        housing = BRepAlgoAPI_Fuse(housing,box(lo,hi)).Shape()
    contacts = [box((x-.57,-.57,-3.7),(x+.57,.57,8.5)) for x in [0,3.96,7.92]]
    for pin in contacts:
        housing = BRepAlgoAPI_Cut(housing,pin).Shape()
    parts = [('housing',housing,(.90,.90,.85))]+[
        ('contact '+str(i+1),pin,(.68,.70,.73)) for i,pin in enumerate(contacts)]
    document = TDocStd_Document(TCollection_ExtendedString('B3P-VH preview'))
    shapes = XCAFDoc_DocumentTool.ShapeTool_s(document.Main())
    colors = XCAFDoc_DocumentTool.ColorTool_s(document.Main())
    for name,solid,color in parts:
        assert BRepCheck_Analyzer(solid).IsValid(),name
        label = shapes.AddShape(solid,False)
        TDataStd_Name.Set_s(label,TCollection_ExtendedString(name))
        colors.SetColor(label,Quantity_Color(*color,Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
    writer = STEPCAFControl_Writer()
    writer.SetColorMode(True)
    writer.SetNameMode(True)
    assert writer.Transfer(document,STEPControl_AsIs)
    output.parent.mkdir(exist_ok=True)
    assert writer.Write(str(output))==IFSelect_RetDone
    output.write_text('\n'.join(line.rstrip() for line in output.read_text().splitlines())+'\n')
    return output


if __name__ == '__main__':
    print(generate())
