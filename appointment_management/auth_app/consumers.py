from channels.generic.websocket import AsyncWebsocketConsumer

class MyConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.accept()
        print("WebSocket connection established")

    async def disconnect(self, close_code):
        # Perform cleanup or additional actions upon disconnect
        print("WebSocket connection closed")

    async def send(self, text_data=None, bytes_data=None, close=False):         
        print(text_data, "=====")
        return await super().send(text_data, bytes_data, close)
    
    async def receive(self, text_data):
        await self.send(text_data=text_data)
        print(text_data, "-----", self)
            
            
# class messageBack(AsyncWebsocketConsumer):    
#     async def connect(self):
#         await self.accept()
#         print("WebSocket connection established")

#     async def sendBack(self):
#         return await super().send()





# from channels.generic.websocket import AsyncJsonWebsocketConsumer

# class MyConsumer(AsyncJsonWebsocketConsumer):
      
#       async def connect(self):
#            await self.accept()
#            print("Connected")

#       async def receive(self, text_data=None, bytes_data=None, **kwargs):
#             if text_data == 'PING':
#                  await self.send('PONG')


# from channels.generic.websocket import AsyncWebsocketConsumer
# import json

# class MyConsumer(AsyncWebsocketConsumer):

#     async def connect(self):
#         self.group_name = 'chat_group'
#         await self.channel_layer.group_add(
#             self.group_name,
#             self.channel_name
#         )
#         await self.accept()
#         print("WebSocket connection established")

#     async def disconnect(self, close_code):
#         await self.channel_layer.group_discard(
#             self.group_name,
#             self.channel_name
#         )
#         print("WebSocket connection closed")

#     async def receive(self, text_data):
#         message = json.loads(text_data)

#         # Broadcast message to group
#         await self.channel_layer.group_send(
#             self.group_name,
#             {
#                 'type': 'chat_message',
#                 'message': message
#             }
#         )

#     async def chat_message(self, event):
#         message = event['message']
        
#         # Send message to WebSocket
#         await self.send(text_data=json.dumps(message))
#         print(f"Message sent to group: {message}")
