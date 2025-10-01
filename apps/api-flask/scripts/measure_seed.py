import cv2
import numpy as np
from sklearn.cluster import KMeans
import pandas as pd
import math

from PIL import Image
import shutil

from PIL import Image as Img
import os
import io
#import warnings
from io import BytesIO
import sys
#from fpdf import FPDF
import warnings
warnings.filterwarnings("ignore")


#warnings.filterwarnings("ignore", category=FutureWarning)
#warnings.filterwarnings("ignore", category=UserWarning)


take_photo_flag = False
coin_diameter = None
#ppmm=0
df = None

options = ['Length',
'Width',
'Area',
'Perimeter',
'Min_Radius',
'Max_Radius',
'Major_Axis',
'Minor_Axis',
'Min_Diameter',
'Max_Diameter',
'Avg_Diameter',
'Density',
'Roundness',
'Compactness',
'Elongation',
'Roughness',
'Perimeter_Ratio',
'Thickness_max',
'Thickness_min']


selected_options = []
selected_variable =[]
# create a dictionary to map the option strings to their corresponding variables
option_var_mapping = {
    "Length": "lengths",
    "Width": "widths",
    "Area": "areas",
    "Perimeter": "perimeters",
    "Min_Radius": "min_radiis",
    "Max_Radius": "max_radiis",
    "Major_Axis": "ma_axs",
    "Minor_Axis": "mi_axs",
    "Min_Diameter": "mi_dias",
    "Max_Diameter": "ma_dias",
    "Avg_Diameter": "av_dias",
    "Density": "mn_densitys",
    "Roundness": "roundnesss",
    "Compactness": "compactnesss",
    "Elongation": "elongations",
    "Roughness": "roughnesss",
    "Perimeter_Ratio": "pr_ratios",
    "Thickness_max": "ma_thicknesss",
    "Thickness_min": "mi_thicknesss"
}




def measure_seed(min_area_slider,max_area_slider,parameterselection,original_filename,processed_filename,excel_filename1,excel_filename2,excel_filename3):
    file_path = os.getcwd()
    img2= cv2.imread(file_path + original_filename)
    global ppmm, areas, widths, ma_axs, mi_axs, mi_dias, ma_dias, av_dias, perimeters, min_radiis, max_radiis, mn_densitys, roundnesss, compactnesss, elongations, roughnesss, pr_ratios, ma_thicknesss, mi_thicknesss, lengths,df,data,data1,data2
    selected_options = parameterselection.split(',')
    # Convert the image to grayscale
    gray = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    # Apply thresholding to segment the grains
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 5)

    # Create a kernel for morphological operations
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))

    # Apply morphological closing to fill gaps in the contours
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    # Find the contours of the grains
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Filter contours based on area
    #min_area_threshold = min_area_slider.get()
    #max_area_threshold = max_area_slider.get()
    min_area_threshold = min_area_slider
    max_area_threshold = max_area_slider


    filtered_contours = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if min_area_threshold < area < max_area_threshold:
            filtered_contours.append(contour)

    if not filtered_contours:
        # Handle the case when no valid contours are found
        print("Error: No valid contours found. Adjust the area thresholds or check the image.")
        return

    # Initialize variables to store grain properties
    areas = []
    lengths = []
    widths = []
    ma_axs = []
    mi_axs = []
    mi_dias = []
    ma_dias = []
    av_dias = []
    perimeters = []
    min_radiis = []
    max_radiis = []
    mn_densitys = []
    roundnesss = []
    compactnesss = []
    elongations = []
    roughnesss = []
    pr_ratios = []
    ma_thicknesss = []
    mi_thicknesss = []
    count = 0
    # Iterate through the filtered contours and calculate the properties of each grain
    for contour in filtered_contours:

        p, q, w, h = cv2.boundingRect(contour)  # changed when joy at SRTC
        # (center_x, center_y), (width, height), rotation_angle = cv2.minAreaRect(contour)
        
        # length = round(height / ppmm, 2)
        # lengths.append(length)
        
        # width = round(width / ppmm, 2)
        # widths.append(width)

        #length = round(h / ppmm, 2)-- changed when joy at SRTC
        #lengths.append(length)

        #width = round(w / ppmm, 2)-- changed when joy at SRTC
        #widths.append(width)

        if len(contour) >= 5:
            count = count + 1
            area = round((cv2.contourArea(contour)) / ppmm, 2)
            if(math.isfinite(area)):
                areas.append(area)
            else:
                areas.append(0)

            perimeter = round((cv2.arcLength(contour, True)) / ppmm, 2)

            if(math.isfinite(perimeter)):
                perimeters.append(perimeter)
            else:
                perimeters.append(0)
            length = round(h / ppmm, 2)
            
            if(math.isfinite(length)):
                lengths.append(length)
            else:
                lengths.append(0)

            width = round(w / ppmm, 2)
            
            if(math.isfinite(width)):
                widths.append(width)
            else:
                widths.append(0)
            ellipse = cv2.fitEllipse(contour)
            (x, y), (MA, ma), angle = ellipse
                
            maj_axis = round(MA / ppmm, 2)
            
            if(math.isfinite(maj_axis)):
                ma_axs.append(maj_axis)
            else:
                ma_axs.append(0)

            min_axis = round(ma / ppmm, 2)
            
            if(math.isfinite(min_axis)):
                mi_axs.append(min_axis)
            else:
                mi_axs.append(0)

            min_dia = round((np.sqrt(4 * area / np.pi)) / ppmm, 2)
            
            if(math.isfinite(min_dia)):
                mi_dias.append(min_dia)
            else:
                mi_dias.append(0)

            max_dia = round((2 * maj_axis) / ppmm, 2)
            
            if(math.isfinite(max_dia)):
                ma_dias.append(max_dia)
            else:
                ma_dias.append(0)

            av_dia = round(((min_dia + max_dia) / 2) / ppmm, 2)
            
            if(math.isfinite(av_dia)):
                av_dias.append(av_dia)
            else:
                av_dias.append(0)

            min_radius = round((min_dia / 2) / ppmm, 2)
            
            if(math.isfinite(min_radius)):
                min_radiis.append(min_radius)
            else:
                min_radiis.append(0)

            max_radius = round((max_dia / 2) / ppmm, 2)
            
            if(math.isfinite(max_radius)):
                max_radiis.append(max_radius)
            else:
                max_radiis.append(0)

            perimeter_sq = round(perimeter ** 2, 2)
            
            if(math.isfinite(perimeter_sq) and float(perimeter_sq) == 0.0):
                mn_density = 0
            else:
                mn_density = round((area / perimeter_sq) / ppmm, 2)
            mn_densitys.append(mn_density)

            if(math.isfinite(MA) and float(MA) == 0.0):
                roundness = 1
            else:
                roundness = round((4 * area / (np.pi * (MA) ** 2)) / ppmm, 2)
            roundnesss.append(roundness)

            if(math.isfinite(perimeter) and float(perimeter) == 0.0):
                compactness = 0
            else:
                compactness = round((np.sqrt(area) / (perimeter / 4)) / ppmm, 2)
            compactnesss.append(compactness)

            if(math.isfinite(min_axis) and float(min_axis) == 0.0):
                elongation = 0
            else:
                elongation = round((maj_axis / min_axis) / ppmm, 2)
            elongations.append(elongation)

            if(math.isfinite(area) and float(area) == 0.0):
                roughness = 0
            else:
                roughness = round((perimeter / area) / ppmm, 2)
            roughnesss.append(roughness)

            if(math.isfinite(width) and float(width) == 0.0):
                pr_ratio = 0
            else:
                pr_ratio = round((length / width) / ppmm, 2)
            pr_ratios.append(pr_ratio)

            if(math.isfinite(maj_axis) and float(maj_axis) == 0.0):
                ma_thicknesss.append(0)
            else:
                ma_thickness = round(((width / 2) / maj_axis) / ppmm, 2)
                ma_thicknesss.append(ma_thickness)

            if(math.isfinite(min_axis) and float(min_axis) == 0.0):
                mi_thickness = 0
            else:
                mi_thickness = round(((length / 2) / min_axis) / ppmm, 2)
            mi_thicknesss.append(mi_thickness)

    selected_variables = []

    # Check if selected_options is empty
    if not selected_options:
        selected_variables.append(lengths)  # Add lengths if no option is selected
    else:
        for option in selected_options:
            selected_variables.append(globals().get(option))

    X = np.array(selected_variables)
    X = X.reshape(-1, 1)  # Convert to a two-dimensional array with one column
    # print('done')
    # Plot the clusters on the original image
    img_copy = img2.copy()
    for i, contour in enumerate(filtered_contours):
        color = (0, 0, 255)
        cv2.drawContours(img_copy, [contour], -1, color, 2)
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
        else:
            cX = 0
            cY = 0

        cv2.putText(img_copy, str(i + 1), (cX, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)

    processed_img = cv2.cvtColor(img_copy, cv2.COLOR_BGR2RGB)
    cv2.imwrite(file_path + '/' + processed_filename,processed_img)
    #print(processed_img)


    # Create a dataframe to store the grain characteristics
    data = {"Grain ID": range(1, count + 1),
            "Length": lengths,
            "Width": widths,
            "Area": areas,
            "Perimeter": perimeters,
            "Min Radius": min_radiis,
            "Max Radius": max_radiis,
            "Major Axis": ma_axs,
            "Minor Axis": mi_axs,
            "Min Diameter": mi_dias,
            "Max Diameter": ma_dias,
            "Avg Diameter": av_dias,
            "Density": mn_densitys,
            "Roundness": roundnesss,
            "Compactness": compactnesss,
            "Elongation": elongations,
            "Roughness": roughnesss,
            "Perimeter Ratio": pr_ratios,
            "Thickness_max": ma_thicknesss,
            "Thickness_min": mi_thicknesss}

    # print(len(data["Grain ID"]))
    # print(len(data["Length"]))
    # print(len(data["Width"]))
    # print(len(data["Area"]))
    # print(len(data["Perimeter"]))
    # print(len(data["Min Radius"]))
    # print(len(data["Max Radius"]))
    # print(len(data["Major Axis"]))
    # print(len(data["Minor Axis"]))
    # print(len(data["Min Diameter"]))
    # print(len(data["Max Diameter"]))
    # print(len(data["Avg Diameter"]))
    # print(len(data["Density"]))
    # print(len(data["Roundness"]))
    # print(len(data["Compactness"]))
    # print(len(data["Elongation"]))
    # print(len(data["Roughness"]))
    # print(len(data["Perimeter Ratio"]))
    # print(len(data["Thickness_max"]))
    # print(len(data["Thickness_min"]))
    df = pd.DataFrame(data)

    # Export the dataframe as an Excel sheet
    df.to_excel(file_path + excel_filename3, index=False)

    data1 = {"Grain ID": range(1, count + 1),
            "Length": lengths,
            "Width": widths,
            "Area": areas,
            "Perimeter": perimeters,
            "Min Radius": min_radiis,
            "Max Radius": max_radiis,
            "Min Dia": mi_dias,
            "Max Dia": ma_dias,
            "Avg Dia": av_dias,}
    
    # print(len(data1["Grain ID"]))
    # print(len(data1["Length"]))
    # print(len(data1["Width"]))
    # print(len(data1["Area"]))
    # print(len(data1["Perimeter"]))
    # print(len(data1["Min Radius"]))
    # print(len(data1["Max Radius"]))
    # print(len(data1["Min Dia"]))
    # print(len(data1["Max Dia"]))
    # print(len(data1["Avg Dia"]))
    
    df1 = pd.DataFrame(data1)

    # Export the dataframe as an Excel sheet
    df1.to_excel(file_path + excel_filename1, index=False)
    excel_file1 = file_path + excel_filename1
    data1 = pd.read_excel(excel_file1)

    data2 = {"Grain ID": range(1, count + 1),
            "MajAxis": ma_axs,
            "MiAxis": mi_axs,
            "Density": mn_densitys,
            "Roundns": roundnesss,
            "Compactns": compactnesss,
            "Elongn": elongations,
            "Roughns": roughnesss,
            "PeriRatio": pr_ratios,
            "Th_Max": ma_thicknesss,
            "Th_Min": mi_thicknesss}

    df2 = pd.DataFrame(data2)
    # Export the dataframe as an Excel sheet
    df2.to_excel(file_path + excel_filename2, index=False)
    excel_file2 = file_path + excel_filename2
    data2 = pd.read_excel(excel_file2)
    sys.stdout.flush()

# min_area_slider=0
# max_area_slider=1000
# cluster_selection=2
# ppmm=24.0
# parameterselection='lengths,widths,areas,perimeters,min_radiis,max_radiis,ma_axs,mi_axs,mi_dias,ma_dias,av_dias,mn_densitys,roundnesss,compactnesss,elongations,roughnesss,pr_ratios,ma_thicknesss,mi_thicknesss'
# original_filename='/storage/davidenochk/original_img.png'
# processed_filename='/storage/davidenochk/measure_seed_img.png'
# excel_filename1='/storage/davidenochk/measure_seeds1.xlsx'
# excel_filename2='/storage/davidenochk/measure_seeds2.xlsx'
# excel_filename3='/storage/davidenochk/grains.xlsx'

min_area_slider=int(sys.argv[1])
max_area_slider=int(sys.argv[2])
cluster_selection=int(sys.argv[3])
ppmm=float(sys.argv[4])
parameterselection=sys.argv[5]
original_filename=sys.argv[6]
processed_filename=sys.argv[7]
excel_filename1=sys.argv[8]
excel_filename2=sys.argv[9]
excel_filename3=sys.argv[10]

# print(min_area_slider,max_area_slider,cluster_selection,ppmm,parameterselection,original_filename, processed_filename, excel_filename1, excel_filename2, excel_filename3)

def call(min_area_slider,max_area_slider,parameterselection,original_filename,processed_filename,excel_filename1,excel_filename2,excel_filename3):
    try:
        measure_seed(min_area_slider,max_area_slider,parameterselection,original_filename,processed_filename,excel_filename1,excel_filename2,excel_filename3)
        print('Generated successfully')
        sys.stdout.flush()
    except Exception as error:
        print('Error:')
        print(error)
        sys.stdout.flush()
        
call(min_area_slider,max_area_slider,parameterselection,original_filename,processed_filename,excel_filename1,excel_filename2,excel_filename3)