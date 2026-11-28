#include "SmartRouter2.h"
#include <climits>
#include "Queue.h"

using namespace omnetpp;
using namespace queueing;

Define_Module(SmartRouter2);

void SmartRouter2::handleMessage(cMessage *msg)
{
    int selectedQueue = 0;
    int minLength = INT_MAX;

    for (int i = 0; i < gateSize("out"); i++) {

        Queue *queue = check_and_cast<Queue *>(
            gate("out", i)->getNextGate()->getOwnerModule()
        );

        int length = queue->length();

        if (length < minLength) {
            minLength = length;
            selectedQueue = i;
        }
    }

    send(msg, "out", selectedQueue);
}
