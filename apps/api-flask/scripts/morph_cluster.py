import cv2
import numpy as np
from sklearn.cluster import KMeans
import pandas as pd
import math
import warnings
warnings.filterwarnings("ignore")

#from PIL import Image as Img
import os
import io
#import warnings
from io import BytesIO
#from fpdf import FPDF
import sys


#img2=cv2.imread("/var/www/carey/careyjoehln/portal/morphologicalclusteringoutput/decoded_image.png")
#file_path=""

def morph_clustering(min_area_slider,max_area_slider,cluster_selection,ppmm,parameterselection,original_filename, processed_filename,excel_filename1,excel_filename2):
    print('RUNNING MORPH CLUSTERING')
    file_path = os.getcwd()
    img2 = cv2.imread(file_path + original_filename)
    global selected_options, areas, widths, ma_axs, mi_axs, mi_dias, ma_dias, av_dias, perimeters, min_radiis, max_radiis, mn_densitys, roundnesss, compactnesss, elongations, roughnesss, pr_ratios, ma_thicknesss, mi_thicknesss, lengths,df,data,data1,data2
    selected_options = parameterselection.split(',')
    min_area_slider=float(min_area_slider)
    max_area_slider=float(max_area_slider)
    # update_selected_options(parameterselections)
    # print(selected_options)
    # Convert the image to grayscale
    gray = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    # Apply thresholding to segment the grains
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 5)

    # Create a kernel for morphological operations
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))

    # Apply morphological closing to fill gaps in the contours
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    # Find the contours of the grains
    contours, _ = cv2.findContours(closed.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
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
    cluster = []
    # Iterate through the filtered contours and calculate the properties of each grain
    for contour in filtered_contours:
        area = round((cv2.contourArea(contour)) / ppmm, 2)
        if(math.isfinite(area)):
            areas.append(area)
        else:
            areas.append(0)

        perimeter = round((cv2.arcLength(contour, True)) / ppmm, 2)
        perimeters.append(perimeter)

        #p, q, w, h = cv2.boundingRect(contour)-- changed when joy at SRTC
        (center_x, center_y), (width, height), rotation_angle = cv2.minAreaRect(contour)
        #Changed on 16/2/24
        if width > height:
            length = width
            width = height
        else:
            length = height
            width = width
            
        length = round(width / ppmm, 2) #it was length = round(height / ppmm, 2)
        lengths.append(length)
        
        width = round(height / ppmm, 2)#it was width = round(width / ppmm, 2)
        widths.append(width)

        #length = round(h / ppmm, 2)-- changed when joy at SRTC
        #lengths.append(length)

        #width = round(w / ppmm, 2)-- changed when joy at SRTC
        #widths.append(width)

        if len(contour) >= 5:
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

            if(perimeter_sq==0 or MA==0 or min_axis==0 or maj_axis==0 or area==0 or math.isnan(min_axis) or not math.isfinite(MA) or not math.isfinite(maj_axis) or not math.isfinite(maj_axis)):
                mn_densitys.append(0)
                roundnesss.append(0)
                compactnesss.append(0)
                elongations.append(0)
                roughnesss.append(0)
                pr_ratios.append(0)
                ma_thicknesss.append(0)
                mi_thicknesss.append(0)
                # print('Alert: Unable to divide by 0')
            else:
                mn_density = round((area / perimeter_sq) / ppmm, 2)
                if(math.isfinite(mn_density)):
                    mn_densitys.append(mn_density)
                else:
                    mn_densitys.append(0)

                roundness = round((4 * area / (np.pi * (MA) ** 2)) / ppmm, 2)
                if(math.isfinite(roundness)):
                    roundnesss.append(roundness)
                else:
                    roundnesss.append(0)

                compactness = round((np.sqrt(area) / (perimeter / 4)) / ppmm, 2)
                if(math.isfinite(compactness)):
                    compactnesss.append(compactness)
                else:
                    compactnesss.append(0)

                elongation = round((maj_axis / min_axis) / ppmm, 2)
                if(math.isfinite(elongation)):
                    elongations.append(elongation)
                else:
                    elongations.append(0)

                roughness = round((perimeter / area) / ppmm, 2)
                if(math.isfinite(roughness)):
                    roughnesss.append(roughness)
                else:
                    roughnesss.append(0)

                pr_ratio = round((length / width) / ppmm, 2)
                if(math.isfinite(pr_ratio)):
                    pr_ratios.append(pr_ratio)
                else:
                    pr_ratios.append(0)

                ma_thickness = round(((width / 2) / maj_axis) / ppmm, 2)
                if(math.isfinite(ma_thickness)):
                    ma_thicknesss.append(ma_thickness)
                else:
                    ma_thicknesss.append(0)

                mi_thickness = round(((length / 2) / min_axis) / ppmm, 2)
                if(math.isfinite(mi_thickness)):
                    mi_thicknesss.append(mi_thickness)
                else:
                    mi_thicknesss.append(0)
        else:
            ma_axs.append(0)
            mi_axs.append(0)
            mi_dias.append(0)
            ma_dias.append(0)
            av_dias.append(0)
            min_radiis.append(0)
            max_radiis.append(0)
            mn_densitys.append(0)
            roundnesss.append(0)
            compactnesss.append(0)
            elongations.append(0)
            roughnesss.append(0)
            pr_ratios.append(0)
            ma_thicknesss.append(0)
            mi_thicknesss.append(0)
    # print('Finally here')
    selected_variables = []
    # print(selected_options)
    # Check if selected_options is empty
    if not selected_options:
        selected_variables.append(lengths)  # Add lengths if no option is selected
    else:
        for option in selected_options:
            selected_variables.append(globals().get(option))
    X = np.array(selected_variables)
    X = X.reshape(-1, 1)  # Convert to a two-dimensional array with one column

    #clusters_num = cluster_selection.get()
    clusters_num = cluster_selection

    if not clusters_num:
        clusters_num = 2
        
    kmeans = KMeans(n_clusters=int(clusters_num), random_state=0).fit(X)

    # Get the cluster labels for each grain
    labels = kmeans.labels_


    # Plot the clusters on the original image
    img_copy = img2.copy()
    for i, contour in enumerate(filtered_contours):
        # print(i, contour)
        color = (0, 0, 255) if labels[i] == 0 else (0, 255, 0) if labels[i] == 1 else (255, 0, 0)
        cv2.drawContours(img_copy, [contour], -1, color, 2)
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
        else:
            cX = 0
            cY = 0

        cv2.putText(img_copy, str(i + 1), (cX, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        cluster.append(labels[i])
        data = {
            # "Grain ID": range(1, len(cluster) + 1),
            #    "Cluster ID": cluster,
                "Length": lengths,
              "Width": widths,
              "Area": areas,
             "Perimeter": perimeters,
             "Min_Radius": min_radiis,
             "Max_Radius": max_radiis,
             "Major_Axis": ma_axs,
             "Minor_Axis": mi_axs,
              "Min_Diameter": mi_dias,
             "Max_Diameter": ma_dias,
              "Avg_Diameter": av_dias,
             "Density": mn_densitys,
               "Roundness": roundnesss,
             "Compactness": compactnesss,
              "Elongation": elongations,
              "Roughness": roughnesss,
              "Perimeter_Ratio": pr_ratios,
             "Thickness_max": ma_thicknesss,
             "Thickness_min": mi_thicknesss }
        
        df1 = pd.DataFrame(data)
        df1.to_excel(file_path + excel_filename1, index=False)
        excel_filec1 = file_path + excel_filename1
        data1 = pd.read_excel(excel_filec1)
        number_of_grains = len(cluster)
        number_of_clusters = len(set(cluster))  # Assuming `cluster` is a list or array
        data = {
        "Number of grains": [number_of_grains],
        "Number of clusters": [number_of_clusters]
        }
        # print(data)
        df2 = pd.DataFrame(data)
        df2.to_excel(file_path + excel_filename2, index=False)
        excel_filec2 = file_path + excel_filename2
        data2 = pd.read_excel(excel_filec2)

        processed_img = cv2.cvtColor(img_copy, cv2.COLOR_BGR2RGB)
        # print('Writing image')
        cv2.imwrite(file_path + processed_filename,processed_img)

    
     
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



# min_area_slider=0
# max_area_slider=1000
# cluster_selection=2
# ppmm=24.0
# parameterselection='lengths,widths,areas,perimeters,min_radiis,max_radiis,ma_axs,mi_axs,mi_dias,ma_dias,av_dias,mn_densitys,roundnesss,compactnesss,elongations,roughnesss,pr_ratios,ma_thicknesss,mi_thicknesss'
# original_filename='/storage/davidenochk/original_img.png'
# processed_filename='/storage/davidenochk/morph_clustered_img.png'
# excel_filename1='/storage/davidenochk/morph_clustered1.xlsx'
# excel_filename2='/storage/davidenochk/morph_clustered2.xlsx'


min_area_slider=int(sys.argv[1])
max_area_slider=int(sys.argv[2])
cluster_selection=int(sys.argv[3])
ppmm=float(sys.argv[4])
parameterselection=sys.argv[5]
original_filename=sys.argv[6]
processed_filename=sys.argv[7]
excel_filename1=sys.argv[8]
excel_filename2=sys.argv[9]

# print(min_area_slider,max_area_slider,cluster_selection,ppmm,parameterselection,original_filename, processed_filename, excel_filename1, excel_filename2)

def call(min_area_slider,max_area_slider,cluster_selection,ppmm,original_filename, processed_filename, excel_filename1, excel_filename2):
    try:
        morph_clustering(min_area_slider,max_area_slider,cluster_selection,ppmm,parameterselection,original_filename, processed_filename, excel_filename1, excel_filename2)
        print('Generated successfully')
        sys.stdout.flush()
    except Exception as error:
        print('Error:')
        print(error)
        sys.stdout.flush()

call(min_area_slider,max_area_slider,cluster_selection,ppmm,original_filename, processed_filename, excel_filename1, excel_filename2)