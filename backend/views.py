

from django.http import JsonResponse, HttpRequest, HttpResponse
from django.shortcuts import render
from django.db import connection

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from rest_framework.decorators import api_view

import datetime

from . import serializers


def index(request):
    return render(request, 'index.html', {"now": datetime.datetime.now()})


def money(request):
    return JsonResponse({
        'money': 500
    })

# Create a new Stock
@extend_schema(
    request=serializers.StockSerializer,
    responses={404: 'slug not found'},
)
@api_view(["POST"])
def add_stock(request: HttpRequest, *args, **kwargs):
    try:
        serializer = serializers.StockSerializer(data=request.data)
        if serializer.is_valid():
            name = serializer.data['name']
            value = serializer.data['value']
            
            with connection.cursor() as crs:
                crs.execute(f"""
                    INSERT INTO Stocks (name, value)
                        VALUES ('{name}', {value})
                        RETURNING id, name, value
                """)
                inserted_row = crs.fetchone()
                return JsonResponse({
                    'message': "Successfully appended data into table",
                    'inserted': {
                        'id': inserted_row[0],
                        'name': inserted_row[1],
                        'value': inserted_row[2]
                    }
                })
        else:
            return JsonResponse(serializer.errors, status=400)
    except Exception as e:
        print(e)
        return HttpResponse(f"Error in Loading Json: {str(e)}")


## Get All Stocks
def arr_to_described_stock(arr):
    return [
        {
            "name": x[0],
            "value": x[1],
            "id": x[2],
            "referenced_id": x[3]
        } for x in arr
    ]

@extend_schema(
    parameters=[serializers.AllStocksSerializer],
    description="Get a list of all Stocks in the Table",
)
@api_view(["GET"])
def get_stocks(request: HttpRequest,  *args, **kwargs):
    try:
        serializer = serializers.AllStocksSerializer(data=request.GET.dict())
        if serializer.is_valid():
            comparator = serializer.data['comparator']
            compare_to = serializer.data['compare_to']
                
            with connection.cursor() as crs:
                # Comparator not passed
                if not comparator in ["<", ">", ">=", "<=", "="] or not compare_to:
                    crs.execute(f"""
                        SELECT * From Stocks;
                    """)
                    
                    return JsonResponse({
                        "message": "Successful",
                        "stocks": arr_to_described_stock(crs.fetchall())
                    })
                else: # Comparator Passed
                    crs.execute(f"""
                        SELECT * FROM Stocks
                            WHERE value {comparator} {compare_to};        
                    """)
                    
                    return JsonResponse({
                        'message': "Successful",
                        'stocks': arr_to_described_stock(crs.fetchall())
                    })
        else:
            return JsonResponse({
                    'message': "Invalid Serialized Response",
                    'input': serializer.initial_data
                })
    except Exception as e:
        return JsonResponse({
            "message": f"Error: {str(e)}"
        })
        
        
@extend_schema(
    request=serializers.SQLSerializer,
    description="Run any SQL command"
)
@api_view(['POST'])
def run_raw_sql(request: HttpRequest):
    serializer = serializers.SQLSerializer(data=request.data)
    print(serializer)
    if serializer.is_valid():
        raw_sql = serializer.data['raw_sql']
        with connection.cursor() as crs:
            crs.execute(raw_sql)
            print(crs.description)
            
            return JsonResponse({
                'values': crs.fetchall(),
                'cols': [x[0] for x in crs.description]
            })
    else:
        return JsonResponse({
            'error': 'Serializer is invalid'
        })