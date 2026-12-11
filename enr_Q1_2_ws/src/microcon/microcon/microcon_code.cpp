String hi = "hi";
String hello = "hello";
int num = 1;
unsigned long lasttcount = 0;

void setup(){
    Serial.begin(115200);
}

void loop(){
    // Check if ROS 2 sent any incoming data
    if(Serial.available()){
        // Read incoming data until the newline character is received
        String data = Serial.readStringUntil('\n');
        data.trim(); 
        
        if(data == hi){
            Serial.println("hello");
        }
        else if(data == hello){
            Serial.println("hi");
        }

        }

    //sending counting numbers
    unsigned long time = millis();
    
    // Non-blocking timer: Checks if 1000 milliseconds have passed
    if(time - lasttcount >= 1000){
    Serial.println(num); // println automatically adds the \n character
    num++;
    lasttcount = time; // Reset the timer for the next second
    }
    

}