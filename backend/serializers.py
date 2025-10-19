from rest_framework import serializers

class StockSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=250)
    value = serializers.IntegerField()
    
class AllStocksSerializer(serializers.Serializer):
    comparator = serializers.CharField(max_length=2)
    compare_to = serializers.IntegerField()
    
class SQLSerializer(serializers.Serializer):
    raw_sql = serializers.CharField()