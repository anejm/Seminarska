
#include <omnetpp.h>
#include <vector>
#include "Queue.h"
#include "SmartRouter.h"

using namespace omnetpp;
using namespace queueing;

Define_Module(SmartRouter);

void SmartRouter::initialize()
{
    for (int i = 0; i < gateSize("out"); i++) {
        cModule *q = gate("out", i)->getNextGate()->getOwnerModule();
        queues.push_back(check_and_cast<Queue *>(q));
    }
}

int SmartRouter::load(int i)
{
    return queues[i]->length();
}

int SmartRouter::bestOfTwo()
{
    int n = queues.size();

    int a = intuniform(0, n - 1);
    int b = intuniform(0, n - 2);

    if (b >= a)
        b++;

    int la = load(a);
    int lb = load(b);

    if (la == lb)
        return a;

    return la < lb ? a : b;
}

void SmartRouter::handleMessage(cMessage *msg)
{
    int k = bestOfTwo();
    send(msg, "out", k);
}
